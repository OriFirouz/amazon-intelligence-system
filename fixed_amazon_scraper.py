#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🔧 FIXED AMAZON SCRAPING FUNCTION
תיקון פונקציית גריפת נתונים מ-Amazon
"""

import requests
from bs4 import BeautifulSoup
import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import undetected_chromedriver as uc

def scrape_amazon_with_selenium(asin):
    """
    Scrape Amazon data using Selenium for better success rate
    """
    try:
        print(f"🌐 Scraping {asin} with Selenium...")
        
        # Setup Chrome options
        options = uc.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
        
        # Create driver
        driver = uc.Chrome(options=options)
        driver.implicitly_wait(10)
        
        # Navigate to product page
        url = f"https://www.amazon.com/dp/{asin}"
        driver.get(url)
        time.sleep(3)
        
        result = {
            'title': '',
            'bullets': [],
            'main_image': ''
        }
        
        # Extract title
        try:
            title_element = driver.find_element(By.ID, 'productTitle')
            result['title'] = title_element.text.strip()
            print(f"  ✅ Title: {result['title'][:50]}...")
        except:
            print("  ⚠️ Title not found")
        
        # Extract bullets
        try:
            # Try method 1: feature-bullets
            bullets = []
            feature_div = driver.find_element(By.ID, 'feature-bullets')
            bullet_elements = feature_div.find_elements(By.CSS_SELECTOR, 'span.a-list-item')
            
            for bullet in bullet_elements:
                text = bullet.text.strip()
                if text and not text.startswith('Make sure') and not text.startswith('Note:'):
                    bullets.append(text)
            
            if not bullets:
                # Try method 2: alternative selector
                bullet_elements = driver.find_elements(By.CSS_SELECTOR, 'ul.a-unordered-list.a-vertical.a-spacing-mini span.a-list-item')
                for bullet in bullet_elements:
                    text = bullet.text.strip()
                    if text:
                        bullets.append(text)
            
            result['bullets'] = bullets[:5]  # Take first 5
            print(f"  ✅ Bullets: {len(result['bullets'])} found")
        except:
            print("  ⚠️ Bullets not found")
        
        # Extract main image
        try:
            img_element = driver.find_element(By.ID, 'landingImage')
            result['main_image'] = img_element.get_attribute('src')
            print(f"  ✅ Image URL captured")
        except:
            try:
                # Alternative: imageBlock
                img_element = driver.find_element(By.CSS_SELECTOR, '#imageBlock img')
                result['main_image'] = img_element.get_attribute('src')
                print(f"  ✅ Image URL captured (alt method)")
            except:
                print("  ⚠️ Image not found")
        
        driver.quit()
        return result
        
    except Exception as e:
        print(f"  ❌ Selenium scraping failed: {e}")
        if 'driver' in locals():
            driver.quit()
        return None

def scrape_amazon_with_requests(asin):
    """
    Fallback: Scrape with requests library
    """
    try:
        print(f"🌐 Scraping {asin} with requests...")
        
        url = f"https://www.amazon.com/dp/{asin}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        result = {
            'title': '',
            'bullets': [],
            'main_image': ''
        }
        
        # Extract title
        title = soup.find('span', {'id': 'productTitle'})
        if title:
            result['title'] = title.text.strip()
            print(f"  ✅ Title found: {result['title'][:50]}...")
        
        # Extract bullets
        bullets = []
        feature_div = soup.find('div', {'id': 'feature-bullets'})
        if feature_div:
            for span in feature_div.find_all('span', {'class': 'a-list-item'}):
                text = span.text.strip()
                if text and not text.startswith('Make sure'):
                    bullets.append(text)
        
        result['bullets'] = bullets[:5]
        if result['bullets']:
            print(f"  ✅ Bullets: {len(result['bullets'])} found")
        
        # Extract main image
        img = soup.find('img', {'id': 'landingImage'})
        if img:
            result['main_image'] = img.get('src', '')
            print(f"  ✅ Image URL found")
        
        return result
        
    except Exception as e:
        print(f"  ❌ Requests scraping failed: {e}")
        return None

def scrape_amazon_data(asin):
    """
    Main function with fallbacks
    """
    print(f"\n{'='*50}")
    print(f"📦 Processing ASIN: {asin}")
    print(f"{'='*50}")
    
    # Try Selenium first
    result = scrape_amazon_with_selenium(asin)
    
    # If failed, try requests
    if not result or not result.get('title'):
        print("  🔄 Trying fallback method...")
        result = scrape_amazon_with_requests(asin)
    
    # Final check
    if result and result.get('title'):
        print(f"  ✅ Successfully scraped {asin}")
    else:
        print(f"  ⚠️ Could not scrape complete data for {asin}")
        # Provide empty structure
        result = {
            'title': f'[Title not found for {asin}]',
            'bullets': [],
            'main_image': ''
        }
    
    return result

# Test the function
if __name__ == "__main__":
    test_asins = ['B07P5K7DQP', 'B0C88BJYX2']
    
    for asin in test_asins:
        data = scrape_amazon_data(asin)
        print("\n📊 Results:")
        print(f"Title: {data['title'][:100] if data['title'] else 'EMPTY'}")
        print(f"Bullets: {len(data['bullets'])} items")
        if data['bullets']:
            print(f"  First bullet: {data['bullets'][0][:100]}...")
        print(f"Image: {'YES' if data.get('main_image') else 'NO'}")
        print("-" * 50)
