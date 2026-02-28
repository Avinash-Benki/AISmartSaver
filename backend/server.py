from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
import requests
from bs4 import BeautifulSoup
from newspaper import Article
from emergentintegrations.llm.chat import LlmChat, UserMessage
import asyncio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60  # 30 days

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============= Models =============
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class User(BaseModel):
    id: str
    email: str
    name: str

class LinkCreate(BaseModel):
    url: str

class Link(BaseModel):
    id: str
    user_id: str
    url: str
    title: Optional[str] = None
    content: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    created_at: datetime
    thumbnail: Optional[str] = None

class Category(BaseModel):
    name: str
    count: int

# ============= Helper Functions =============
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    
    user = await db.users.find_one({"email": email})
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    
    return {"id": str(user["_id"]), "email": user["email"], "name": user["name"]}

async def scrape_article(url: str):
    """Scrape article content from URL"""
    try:
        # Try using newspaper3k first
        article = Article(url)
        article.download()
        article.parse()
        
        return {
            "title": article.title,
            "content": article.text[:5000],  # Limit to 5000 chars for AI processing
            "description": article.meta_description or article.text[:200],
            "thumbnail": article.top_image if article.top_image else None
        }
    except Exception as e:
        logger.error(f"Error scraping with newspaper3k: {e}")
        
        # Fallback to BeautifulSoup
        try:
            response = requests.get(url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title = soup.find('title')
            title = title.get_text() if title else url
            
            # Extract main content
            paragraphs = soup.find_all('p')
            content = ' '.join([p.get_text() for p in paragraphs[:20]])[:5000]
            
            # Extract description
            description_tag = soup.find('meta', attrs={'name': 'description'})
            description = description_tag.get('content') if description_tag else content[:200]
            
            return {
                "title": title,
                "content": content,
                "description": description,
                "thumbnail": None
            }
        except Exception as e2:
            logger.error(f"Error scraping with BeautifulSoup: {e2}")
            return {
                "title": url,
                "content": "",
                "description": "",
                "thumbnail": None
            }

async def classify_content(title: str, content: str, url: str):
    """Use AI to classify content into a category"""
    try:
        # Initialize LLM chat
        llm_key = os.environ.get('EMERGENT_LLM_KEY')
        chat = LlmChat(
            api_key=llm_key,
            session_id=f"classification_{datetime.utcnow().timestamp()}",
            system_message="You are a content classifier. Analyze the given content and return ONLY a single category name (1-2 words max). Categories should be general like: Technology, Business, Health, Entertainment, Education, Science, Sports, News, Finance, Travel, Food, Fashion, Politics, Programming, Design, Marketing, etc. Return ONLY the category name, nothing else."
        ).with_model("openai", "gpt-5.2")
        
        # Create classification prompt
        prompt = f"""
URL: {url}
Title: {title}
Content: {content[:1000]}

Based on the above content, provide a single category name (1-2 words max).
"""
        
        user_message = UserMessage(text=prompt)
        response = await chat.send_message(user_message)
        
        # Clean up response
        category = response.strip().replace('"', '').replace("'", "")
        # Take only first 2 words if multiple words returned
        category_words = category.split()[:2]
        category = ' '.join(category_words).title()
        
        return category
        
    except Exception as e:
        logger.error(f"Error classifying content: {e}")
        return "Uncategorized"

# ============= Auth Routes =============
@api_router.post("/auth/register", response_model=Token)
async def register(user_data: UserRegister):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    user_doc = {
        "email": user_data.email,
        "password": hashed_password,
        "name": user_data.name,
        "created_at": datetime.utcnow()
    }
    
    result = await db.users.insert_one(user_doc)
    
    # Create access token
    access_token = create_access_token(data={"sub": user_data.email})
    
    return {"access_token": access_token, "token_type": "bearer"}

@api_router.post("/auth/login", response_model=Token)
async def login(user_data: UserLogin):
    # Find user
    user = await db.users.find_one({"email": user_data.email})
    if not user or not verify_password(user_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    # Create access token
    access_token = create_access_token(data={"sub": user_data.email})
    
    return {"access_token": access_token, "token_type": "bearer"}

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user

# ============= Link Routes =============
@api_router.post("/links", response_model=Link)
async def create_link(link_data: LinkCreate, current_user: dict = Depends(get_current_user)):
    try:
        # Scrape article content
        scraped_data = await scrape_article(link_data.url)
        
        # Classify content using AI
        category = await classify_content(
            scraped_data["title"],
            scraped_data["content"],
            link_data.url
        )
        
        # Create link document
        link_doc = {
            "user_id": current_user["id"],
            "url": link_data.url,
            "title": scraped_data["title"],
            "content": scraped_data["content"],
            "description": scraped_data["description"],
            "category": category,
            "thumbnail": scraped_data["thumbnail"],
            "created_at": datetime.utcnow()
        }
        
        result = await db.links.insert_one(link_doc)
        link_doc["id"] = str(result.inserted_id)
        
        return Link(**link_doc)
        
    except Exception as e:
        logger.error(f"Error creating link: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing link: {str(e)}")

@api_router.get("/links", response_model=List[Link])
async def get_links(
    category: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    query = {"user_id": current_user["id"]}
    if category:
        query["category"] = category
    
    # Exclude large content field from list view for better performance
    links = await db.links.find(query, {"content": 0}).sort("created_at", -1).to_list(1000)
    
    return [
        Link(
            id=str(link["_id"]),
            user_id=link["user_id"],
            url=link["url"],
            title=link.get("title"),
            content=link.get("content", ""),  # Default empty string since content excluded from query
            description=link.get("description"),
            category=link.get("category"),
            thumbnail=link.get("thumbnail"),
            created_at=link["created_at"]
        )
        for link in links
    ]

@api_router.get("/links/{link_id}", response_model=Link)
async def get_link(link_id: str, current_user: dict = Depends(get_current_user)):
    from bson import ObjectId
    
    try:
        link = await db.links.find_one({"_id": ObjectId(link_id), "user_id": current_user["id"]})
        if not link:
            raise HTTPException(status_code=404, detail="Link not found")
        
        return Link(
            id=str(link["_id"]),
            user_id=link["user_id"],
            url=link["url"],
            title=link.get("title"),
            content=link.get("content"),
            description=link.get("description"),
            category=link.get("category"),
            thumbnail=link.get("thumbnail"),
            created_at=link["created_at"]
        )
    except Exception as e:
        raise HTTPException(status_code=404, detail="Link not found")

@api_router.delete("/links/{link_id}")
async def delete_link(link_id: str, current_user: dict = Depends(get_current_user)):
    from bson import ObjectId
    
    try:
        result = await db.links.delete_one({"_id": ObjectId(link_id), "user_id": current_user["id"]})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Link not found")
        
        return {"message": "Link deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=404, detail="Link not found")

# ============= Category Routes =============
@api_router.get("/categories", response_model=List[Category])
async def get_categories(current_user: dict = Depends(get_current_user)):
    # Aggregate categories with counts
    pipeline = [
        {"$match": {"user_id": current_user["id"]}},
        {"$group": {
            "_id": "$category",
            "count": {"$sum": 1}
        }},
        {"$sort": {"count": -1}}
    ]
    
    categories = await db.links.aggregate(pipeline).to_list(1000)
    
    return [
        Category(name=cat["_id"], count=cat["count"])
        for cat in categories
    ]

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
