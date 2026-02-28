#!/usr/bin/env python3
"""
LinkVault Backend API Testing Suite
Tests all authentication and link management endpoints
"""

import requests
import json
import sys
import os
from datetime import datetime

# Backend URL from environment
BACKEND_URL = "https://smart-bookmarks-3.preview.emergentagent.com/api"

class LinkVaultTester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.auth_token = None
        self.test_user_email = "testuser@linkvault.com"
        self.test_user_password = "TestPassword123!"
        self.test_user_name = "Test User"
        self.created_links = []
        self.results = {
            "passed": 0,
            "failed": 0,
            "errors": []
        }
    
    def log_result(self, test_name, success, message="", response_data=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name}")
        if message:
            print(f"   {message}")
        if response_data and not success:
            print(f"   Response: {response_data}")
        
        if success:
            self.results["passed"] += 1
        else:
            self.results["failed"] += 1
            self.results["errors"].append(f"{test_name}: {message}")
        print()
    
    def test_user_registration(self):
        """Test user registration endpoint"""
        print("🔐 Testing User Registration...")
        
        url = f"{self.base_url}/auth/register"
        payload = {
            "email": self.test_user_email,
            "password": self.test_user_password,
            "name": self.test_user_name
        }
        
        try:
            response = requests.post(url, json=payload, timeout=30)
            
            if response.status_code == 201 or response.status_code == 200:
                data = response.json()
                if "access_token" in data and "token_type" in data:
                    self.auth_token = data["access_token"]
                    self.log_result("User Registration", True, f"User registered successfully, token received")
                    return True
                else:
                    self.log_result("User Registration", False, "Missing access_token or token_type in response", data)
                    return False
            elif response.status_code == 400:
                # User might already exist, try login instead
                self.log_result("User Registration", True, "User already exists (expected behavior)")
                return self.test_user_login()
            else:
                self.log_result("User Registration", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("User Registration", False, f"Request failed: {str(e)}")
            return False
    
    def test_user_login(self):
        """Test user login endpoint"""
        print("🔑 Testing User Login...")
        
        url = f"{self.base_url}/auth/login"
        payload = {
            "email": self.test_user_email,
            "password": self.test_user_password
        }
        
        try:
            response = requests.post(url, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if "access_token" in data and "token_type" in data:
                    self.auth_token = data["access_token"]
                    self.log_result("User Login", True, "Login successful, token received")
                    return True
                else:
                    self.log_result("User Login", False, "Missing access_token or token_type in response", data)
                    return False
            else:
                self.log_result("User Login", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("User Login", False, f"Request failed: {str(e)}")
            return False
    
    def test_get_current_user(self):
        """Test get current user endpoint"""
        print("👤 Testing Get Current User...")
        
        if not self.auth_token:
            self.log_result("Get Current User", False, "No auth token available")
            return False
        
        url = f"{self.base_url}/auth/me"
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "email" in data and "name" in data:
                    self.log_result("Get Current User", True, f"User data retrieved: {data['email']}")
                    return True
                else:
                    self.log_result("Get Current User", False, "Missing required fields in user data", data)
                    return False
            else:
                self.log_result("Get Current User", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Get Current User", False, f"Request failed: {str(e)}")
            return False
    
    def test_create_link(self, test_url="https://example.com"):
        """Test creating a new link"""
        print(f"🔗 Testing Create Link with URL: {test_url}...")
        
        if not self.auth_token:
            self.log_result("Create Link", False, "No auth token available")
            return None
        
        url = f"{self.base_url}/links"
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        payload = {"url": test_url}
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=60)
            
            if response.status_code == 200 or response.status_code == 201:
                data = response.json()
                required_fields = ["id", "user_id", "url", "created_at"]
                if all(field in data for field in required_fields):
                    self.created_links.append(data["id"])
                    category = data.get("category", "No category")
                    title = data.get("title", "No title")
                    self.log_result("Create Link", True, f"Link created: {title} (Category: {category})")
                    return data
                else:
                    self.log_result("Create Link", False, "Missing required fields in response", data)
                    return None
            else:
                self.log_result("Create Link", False, f"HTTP {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            self.log_result("Create Link", False, f"Request failed: {str(e)}")
            return None
    
    def test_get_all_links(self):
        """Test getting all user links"""
        print("📋 Testing Get All Links...")
        
        if not self.auth_token:
            self.log_result("Get All Links", False, "No auth token available")
            return False
        
        url = f"{self.base_url}/links"
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_result("Get All Links", True, f"Retrieved {len(data)} links")
                    return True
                else:
                    self.log_result("Get All Links", False, "Response is not a list", data)
                    return False
            else:
                self.log_result("Get All Links", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Get All Links", False, f"Request failed: {str(e)}")
            return False
    
    def test_get_single_link(self, link_id):
        """Test getting a specific link"""
        print(f"🔍 Testing Get Single Link (ID: {link_id})...")
        
        if not self.auth_token:
            self.log_result("Get Single Link", False, "No auth token available")
            return False
        
        url = f"{self.base_url}/links/{link_id}"
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and data["id"] == link_id:
                    self.log_result("Get Single Link", True, f"Link retrieved: {data.get('title', 'No title')}")
                    return True
                else:
                    self.log_result("Get Single Link", False, "Link ID mismatch or missing", data)
                    return False
            else:
                self.log_result("Get Single Link", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Get Single Link", False, f"Request failed: {str(e)}")
            return False
    
    def test_get_links_by_category(self, category):
        """Test filtering links by category"""
        print(f"🏷️ Testing Get Links by Category: {category}...")
        
        if not self.auth_token:
            self.log_result("Get Links by Category", False, "No auth token available")
            return False
        
        url = f"{self.base_url}/links?category={category}"
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    # Verify all returned links have the correct category
                    correct_category = all(link.get("category") == category for link in data)
                    if correct_category:
                        self.log_result("Get Links by Category", True, f"Retrieved {len(data)} links in category '{category}'")
                        return True
                    else:
                        self.log_result("Get Links by Category", False, f"Some links don't match category '{category}'")
                        return False
                else:
                    self.log_result("Get Links by Category", False, "Response is not a list", data)
                    return False
            else:
                self.log_result("Get Links by Category", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Get Links by Category", False, f"Request failed: {str(e)}")
            return False
    
    def test_get_categories(self):
        """Test getting all categories with counts"""
        print("📊 Testing Get Categories...")
        
        if not self.auth_token:
            self.log_result("Get Categories", False, "No auth token available")
            return False
        
        url = f"{self.base_url}/categories"
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    # Verify each category has name and count
                    valid_categories = all("name" in cat and "count" in cat for cat in data)
                    if valid_categories:
                        self.log_result("Get Categories", True, f"Retrieved {len(data)} categories")
                        return True
                    else:
                        self.log_result("Get Categories", False, "Some categories missing name or count fields")
                        return False
                else:
                    self.log_result("Get Categories", False, "Response is not a list", data)
                    return False
            else:
                self.log_result("Get Categories", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Get Categories", False, f"Request failed: {str(e)}")
            return False
    
    def test_delete_link(self, link_id):
        """Test deleting a link"""
        print(f"🗑️ Testing Delete Link (ID: {link_id})...")
        
        if not self.auth_token:
            self.log_result("Delete Link", False, "No auth token available")
            return False
        
        url = f"{self.base_url}/links/{link_id}"
        headers = {"Authorization": f"Bearer {self.auth_token}"}
        
        try:
            response = requests.delete(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data:
                    self.log_result("Delete Link", True, "Link deleted successfully")
                    return True
                else:
                    self.log_result("Delete Link", False, "Missing success message", data)
                    return False
            else:
                self.log_result("Delete Link", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Delete Link", False, f"Request failed: {str(e)}")
            return False
    
    def run_comprehensive_test(self):
        """Run all tests in sequence"""
        print("🚀 Starting LinkVault Backend API Tests")
        print(f"Backend URL: {self.base_url}")
        print("=" * 60)
        
        # Authentication Tests
        if not self.test_user_registration():
            print("❌ Registration failed, trying login...")
            if not self.test_user_login():
                print("❌ Both registration and login failed. Stopping tests.")
                return False
        
        self.test_get_current_user()
        
        # Link Management Tests
        test_urls = [
            "https://example.com",
            "https://github.com/microsoft/vscode",
            "https://www.bbc.com/news"
        ]
        
        created_links = []
        for url in test_urls:
            link_data = self.test_create_link(url)
            if link_data:
                created_links.append(link_data)
        
        # Test getting all links
        self.test_get_all_links()
        
        # Test getting single link
        if created_links:
            self.test_get_single_link(created_links[0]["id"])
            
            # Test category filtering
            if created_links[0].get("category"):
                self.test_get_links_by_category(created_links[0]["category"])
        
        # Test categories endpoint
        self.test_get_categories()
        
        # Test deleting a link
        if created_links:
            self.test_delete_link(created_links[0]["id"])
        
        # Print summary
        print("=" * 60)
        print("🏁 Test Summary:")
        print(f"✅ Passed: {self.results['passed']}")
        print(f"❌ Failed: {self.results['failed']}")
        
        if self.results['errors']:
            print("\n🚨 Failed Tests:")
            for error in self.results['errors']:
                print(f"   - {error}")
        
        return self.results['failed'] == 0

if __name__ == "__main__":
    tester = LinkVaultTester()
    success = tester.run_comprehensive_test()
    sys.exit(0 if success else 1)