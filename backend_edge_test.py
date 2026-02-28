#!/usr/bin/env python3
"""
LinkVault Backend API Edge Case Testing
Tests error scenarios and edge cases
"""

import requests
import json
import sys

BACKEND_URL = "https://smart-bookmarks-3.preview.emergentagent.com/api"

def test_auth_edge_cases():
    """Test authentication edge cases"""
    print("🔐 Testing Authentication Edge Cases...")
    
    # Test invalid login
    response = requests.post(f"{BACKEND_URL}/auth/login", json={
        "email": "nonexistent@test.com",
        "password": "wrongpassword"
    })
    
    if response.status_code == 401:
        print("✅ Invalid login correctly returns 401")
    else:
        print(f"❌ Invalid login returned {response.status_code}, expected 401")
    
    # Test accessing protected endpoint without token
    response = requests.get(f"{BACKEND_URL}/auth/me")
    
    if response.status_code == 403:
        print("✅ Protected endpoint without token correctly returns 403")
    else:
        print(f"❌ Protected endpoint without token returned {response.status_code}, expected 403")
    
    # Test with invalid token
    headers = {"Authorization": "Bearer invalid_token"}
    response = requests.get(f"{BACKEND_URL}/auth/me", headers=headers)
    
    if response.status_code == 401:
        print("✅ Invalid token correctly returns 401")
    else:
        print(f"❌ Invalid token returned {response.status_code}, expected 401")

def test_link_edge_cases():
    """Test link management edge cases"""
    print("\n🔗 Testing Link Edge Cases...")
    
    # First get a valid token
    login_response = requests.post(f"{BACKEND_URL}/auth/login", json={
        "email": "testuser@linkvault.com",
        "password": "TestPassword123!"
    })
    
    if login_response.status_code != 200:
        print("❌ Could not get auth token for edge case testing")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test invalid URL
    response = requests.post(f"{BACKEND_URL}/links", 
                           json={"url": "not-a-valid-url"}, 
                           headers=headers)
    
    if response.status_code in [400, 422, 500]:
        print("✅ Invalid URL handled appropriately")
    else:
        print(f"❌ Invalid URL returned {response.status_code}, expected error status")
    
    # Test getting non-existent link
    response = requests.get(f"{BACKEND_URL}/links/507f1f77bcf86cd799439011", headers=headers)
    
    if response.status_code == 404:
        print("✅ Non-existent link correctly returns 404")
    else:
        print(f"❌ Non-existent link returned {response.status_code}, expected 404")
    
    # Test deleting non-existent link
    response = requests.delete(f"{BACKEND_URL}/links/507f1f77bcf86cd799439011", headers=headers)
    
    if response.status_code == 404:
        print("✅ Deleting non-existent link correctly returns 404")
    else:
        print(f"❌ Deleting non-existent link returned {response.status_code}, expected 404")

def test_ai_classification():
    """Test AI classification functionality"""
    print("\n🤖 Testing AI Classification...")
    
    # Get auth token
    login_response = requests.post(f"{BACKEND_URL}/auth/login", json={
        "email": "testuser@linkvault.com",
        "password": "TestPassword123!"
    })
    
    if login_response.status_code != 200:
        print("❌ Could not get auth token for AI testing")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test with a tech article
    response = requests.post(f"{BACKEND_URL}/links", 
                           json={"url": "https://techcrunch.com"}, 
                           headers=headers, 
                           timeout=60)
    
    if response.status_code in [200, 201]:
        data = response.json()
        if "category" in data and data["category"]:
            print(f"✅ AI classification working: {data['category']}")
            # Clean up
            requests.delete(f"{BACKEND_URL}/links/{data['id']}", headers=headers)
        else:
            print("❌ AI classification not working - no category assigned")
    else:
        print(f"❌ Link creation failed: {response.status_code}")

if __name__ == "__main__":
    print("🧪 Running Edge Case Tests for LinkVault Backend")
    print("=" * 60)
    
    test_auth_edge_cases()
    test_link_edge_cases()
    test_ai_classification()
    
    print("\n✅ Edge case testing completed")