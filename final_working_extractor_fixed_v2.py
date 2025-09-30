#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Final Working Topics Extractor V2 - Fully Automated
מחלץ Topics אוטומטי לגמרי - גרסה משופרת
"""

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time
import json
import re
from datetime import datetime

class FinalWorkingExtractorV2:
    def __init__(self):
        self.driver = None
        self.debug = True
        self.wait = None
        
    def log(self, message):
        if self.debug:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")
    
    def start_driver(self):
        self.log("🌐 Starting Chrome...")
        options = uc.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        # Add more options for stability
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--start-maximized')
        
        self.driver = uc.Chrome(options=options, version_main=None)
        self.wait = WebDriverWait(self.driver, 20)
        
        # Remove webdriver property
        self.driver.execute_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        
        return self.driver
    
    def click_customer_review_insights(self):
        """Enhanced clicking for Customer Review Insights"""
        self.log("🔍 Looking for Customer Review Insights...")
        
        # Multiple strategies to find and click
        strategies = [
            # Strategy 1: Text contains
            lambda: self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Customer Review Insights')]"),
            # Strategy 2: Partial link text
            lambda: self.driver.find_elements(By.PARTIAL_LINK_TEXT, "Customer Review"),
            # Strategy 3: Class-based
            lambda: self.driver.find_elements(By.XPATH, "//button[contains(., 'Customer Review')]"),
            # Strategy 4: Div or span
            lambda: self.driver.find_elements(By.XPATH, "//div[contains(text(), 'Customer Review')] | //span[contains(text(), 'Customer Review')]"),
            # Strategy 5: Any clickable element
            lambda: self.driver.find_elements(By.XPATH, "//*[@role='button' and contains(., 'Customer Review')]")
        ]
        
        for i, strategy in enumerate(strategies, 1):
            try:
                elements = strategy()
                self.log(f"  Strategy {i}: Found {len(elements)} elements")
                
                for elem in elements:
                    if elem.is_displayed():
                        try:
                            # Try different click methods
                            self.driver.execute_script("arguments[0].scrollIntoView(true);", elem)
                            time.sleep(0.5)
                            
                            # Method 1: Regular click
                            try:
                                elem.click()
                                self.log(f"  ✅ Clicked with strategy {i} - regular click")
                                return True
                            except:
                                pass
                            
                            # Method 2: JavaScript click
                            try:
                                self.driver.execute_script("arguments[0].click();", elem)
                                self.log(f"  ✅ Clicked with strategy {i} - JS click")
                                return True
                            except:
                                pass
                            
                            # Method 3: Action chains
                            try:
                                ActionChains(self.driver).move_to_element(elem).click().perform()
                                self.log(f"  ✅ Clicked with strategy {i} - action chains")
                                return True
                            except:
                                pass
                        except Exception as e:
                            self.log(f"    Failed: {str(e)[:50]}")
            except Exception as e:
                self.log(f"  Strategy {i} error: {str(e)[:50]}")
        
        # If all strategies fail, try JavaScript search
        self.log("  Trying JavaScript search...")
        result = self.driver.execute_script("""
            const allElements = document.querySelectorAll('*');
            for (let elem of allElements) {
                if (elem.textContent && elem.textContent.includes('Customer Review Insights')) {
                    elem.click();
                    return true;
                }
            }
            return false;
        """)
        
        if result:
            self.log("  ✅ Clicked via JavaScript search")
            return True
        
        return False
    
    def switch_to_negative_view_enhanced(self):
        """Enhanced switching to negative view"""
        self.log("🔄 Switching to negative view (enhanced)...")
        
        # Wait for content
        time.sleep(3)
        
        # Try multiple methods
        methods = [
            # Method 1: Shadow DOM (original)
            lambda: self.driver.execute_script("""
                const katButtons = document.querySelectorAll('kat-button');
                for (let katButton of katButtons) {
                    if (katButton.shadowRoot) {
                        const shadowContent = katButton.shadowRoot.textContent?.trim() || '';
                        if (shadowContent.includes('Negative Topics')) {
                            katButton.click();
                            return true;
                        }
                    }
                }
                return false;
            """),
            
            # Method 2: Direct text search
            lambda: self.driver.execute_script("""
                const elements = document.querySelectorAll('*');
                for (let elem of elements) {
                    if (elem.textContent && elem.textContent.includes('Negative Topics') && 
                        !elem.textContent.includes('Positive Topics')) {
                        elem.click();
                        return true;
                    }
                }
                return false;
            """),
            
            # Method 3: Button search
            lambda: self.driver.execute_script("""
                const buttons = document.querySelectorAll('button, [role="button"], kat-button');
                for (let btn of buttons) {
                    const text = btn.textContent || btn.innerText || '';
                    if (text.includes('Negative') || text.includes('Dislike')) {
                        btn.click();
                        return true;
                    }
                }
                return false;
            """),
            
            # Method 4: Tab/Toggle search
            lambda: self.driver.execute_script("""
                const tabs = document.querySelectorAll('[role="tab"], [class*="tab"], [class*="toggle"]');
                for (let tab of tabs) {
                    if (tab.textContent && tab.textContent.includes('Negative')) {
                        tab.click();
                        return true;
                    }
                }
                return false;
            """)
        ]
        
        for i, method in enumerate(methods, 1):
            try:
                result = method()
                if result:
                    self.log(f"  ✅ Clicked Negative Topics with method {i}")
                    time.sleep(2)
                    return True
            except Exception as e:
                self.log(f"  Method {i} failed: {str(e)[:50]}")
        
        return False
    
    def extract_topics_from_page(self):
        """Extract all topics currently visible"""
        topics = []
        
        # Get all text from the page
        body_text = self.driver.find_element(By.TAG_NAME, "body").text
        lines = body_text.split('\n')
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            # Skip headers and non-topic lines
            if not line or line.startswith('B0') or any(skip in line.lower() for skip in [
                'topic/subtopic', '#mentions', 'parent asin', 'category', 'review snippet'
            ]):
                i += 1
                continue
            
            # Look for topics with percentages
            if len(line) < 60 and line and line[0].isalpha():
                # Check next lines for percentage
                for j in range(1, min(5, len(lines) - i)):
                    if i + j < len(lines):
                        next_line = lines[i + j].strip()
                        percent_match = re.search(r'(\d+)\s*\(([0-9.]+%)\)', next_line)
                        if percent_match:
                            topics.append({
                                "topic": line,
                                "mentions": int(re.search(r'(\d+)', percent_match.group(0)).group(1)),
                                "percentage": float(re.search(r'([0-9.]+)%', percent_match.group(0)).group(1))
                            })
                            i += j
                            break
            i += 1
        
        return topics
    
    def scroll_and_extract_all(self):
        """Scroll and extract all topics"""
        all_topics = []
        seen_topics = set()
        
        # Find scrollable container
        containers = self.driver.find_elements(By.CSS_SELECTOR, 
            "div[class*='table'], div[style*='overflow'], div[class*='scroll']")
        
        scrollable = None
        for container in containers:
            try:
                has_scroll = self.driver.execute_script(
                    "return arguments[0].scrollHeight > arguments[0].clientHeight", container)
                if has_scroll:
                    scrollable = container
                    self.log("  Found scrollable container")
                    break
            except:
                continue
        
        # Extract and scroll
        no_new_count = 0
        max_scrolls = 30  # Increased for more thorough extraction
        
        for scroll_num in range(max_scrolls):
            # Extract current visible topics
            current_topics = self.extract_topics_from_page()
            
            # Add new unique topics
            new_count = 0
            for topic in current_topics:
                topic_key = f"{topic['topic']}_{topic['mentions']}"
                if topic_key not in seen_topics:
                    seen_topics.add(topic_key)
                    all_topics.append(topic)
                    new_count += 1
            
            # Check if we're still finding new topics
            if new_count == 0:
                no_new_count += 1
                if no_new_count >= 3:
                    self.log(f"  No new topics for 3 scrolls, total found: {len(all_topics)}")
                    break
            else:
                no_new_count = 0
                self.log(f"  Scroll {scroll_num + 1}: Found {new_count} new topics (total: {len(all_topics)})")
            
            # Scroll
            if scrollable:
                self.driver.execute_script("arguments[0].scrollTop += 300", scrollable)
            else:
                self.driver.execute_script("window.scrollBy(0, 300)")
            
            time.sleep(0.5)
        
        return all_topics
    
    def process_asin(self, asin):
        """Process a single ASIN with enhanced automation"""
        self.log(f"\n{'='*60}")
        self.log(f"📦 Processing ASIN: {asin}")
        self.log('='*60)
        
        results = {
            "asin": asin,
            "positive_topics": [],
            "negative_topics": [],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        try:
            # Navigate to product
            url = f"https://sellercentral.amazon.com/opportunity-explorer/explore/product/{asin}"
            self.log(f"🌐 Navigating to: {url}")
            self.driver.get(url)
            time.sleep(5)
            
            # Scroll to middle of page
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight * 0.5);")
            time.sleep(2)
            
            # Click Customer Review Insights with enhanced method
            clicked = self.click_customer_review_insights()
            
            if not clicked:
                self.log("  ⚠️ Could not click automatically")
                input("  Please manually click 'Customer Review Insights' and press Enter...")
            
            time.sleep(3)
            
            # Extract positive topics (default view)
            self.log("\n🟢 Extracting POSITIVE topics...")
            results["positive_topics"] = self.scroll_and_extract_all()
            self.log(f"  ✅ Found {len(results['positive_topics'])} positive topics")
            
            # Switch to negative view with enhanced method
            self.log("\n🔴 Switching to NEGATIVE topics...")
            
            if not self.switch_to_negative_view_enhanced():
                self.log("  ⚠️ Could not switch automatically")
                input("  Please manually click on 'Negative Topics' button and press Enter...")
            
            time.sleep(2)
            
            # Extract negative topics
            self.log("  Extracting negative topics...")
            all_negative = self.scroll_and_extract_all()
            
            # Filter out duplicates from positive
            positive_topic_names = {t['topic'] for t in results['positive_topics']}
            results["negative_topics"] = [
                t for t in all_negative 
                if t['topic'] not in positive_topic_names
            ]
            
            self.log(f"  ✅ Found {len(results['negative_topics'])} negative topics")
            
        except Exception as e:
            self.log(f"❌ Error processing {asin}: {e}")
            results["error"] = str(e)
        
        return results
    
    def save_results(self, results, format="both"):
        """Save results in JSON and/or Excel format"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save JSON
        if format in ["json", "both"]:
            if isinstance(results, list):
                filename = f"batch_topics_{timestamp}.json"
            else:
                filename = f"topics_{results['asin']}_{timestamp}.json"
            
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            
            self.log(f"💾 JSON saved: {filename}")
        
        # Save Excel
        if format in ["excel", "both"]:
            try:
                import pandas as pd
                
                if not isinstance(results, list):
                    results = [results]
                
                filename = f"topics_analysis_{timestamp}.xlsx"
                
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    # Summary sheet
                    summary_data = []
                    for r in results:
                        summary_data.append({
                            'ASIN': r['asin'],
                            'Positive Topics': len(r.get('positive_topics', [])),
                            'Negative Topics': len(r.get('negative_topics', [])),
                            'Total': len(r.get('positive_topics', [])) + len(r.get('negative_topics', [])),
                            'Timestamp': r.get('timestamp', '')
                        })
                    
                    pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
                    
                    # Detailed sheets
                    for r in results:
                        if r.get('positive_topics'):
                            df = pd.DataFrame(r['positive_topics'])
                            df.to_excel(writer, sheet_name=f"{r['asin'][:10]}_Positive", index=False)
                        
                        if r.get('negative_topics'):
                            df = pd.DataFrame(r['negative_topics'])
                            df.to_excel(writer, sheet_name=f"{r['asin'][:10]}_Negative", index=False)
                
                self.log(f"📊 Excel saved: {filename}")
            except ImportError:
                self.log("⚠️ pandas not installed, skipping Excel export")
    
    def run(self):
        """Main execution"""
        print("\n" + "="*60)
        print("🚀 FINAL WORKING TOPICS EXTRACTOR V2 - ENHANCED")
        print("="*60)
        print("\nFully automated extraction with fallback options!")
        
        # Get ASINs
        print("\nEnter ASINs to process:")
        print("  • Single: B07P5K7DQP")
        print("  • Multiple: B07P5K7DQP,B08N5WRWNW")
        print("  • Press Enter for default: B07P5K7DQP")
        
        user_input = input("\nASINs: ").strip()
        
        if not user_input:
            asins = ["B07P5K7DQP"]
        else:
            asins = [asin.strip() for asin in user_input.split(',')]
        
        print(f"\n📋 Will process {len(asins)} ASIN(s): {', '.join(asins)}")
        
        # Start browser
        self.start_driver()
        
        # Login
        self.driver.get("https://sellercentral.amazon.com/")
        input("\n✅ Please login to Seller Central and press Enter...")
        
        # Process all ASINs
        all_results = []
        
        for i, asin in enumerate(asins, 1):
            if len(asins) > 1:
                print(f"\n📦 Processing {i}/{len(asins)}")
            
            results = self.process_asin(asin)
            all_results.append(results)
            
            # Pause between ASINs
            if i < len(asins):
                self.log("⏰ Waiting 3 seconds before next ASIN...")
                time.sleep(3)
        
        # Save results
        if len(all_results) == 1:
            self.save_results(all_results[0])
        else:
            self.save_results(all_results)
        
        # Final summary
        print("\n" + "="*60)
        print("✅ EXTRACTION COMPLETE!")
        print("="*60)
        
        total_positive = sum(len(r.get('positive_topics', [])) for r in all_results)
        total_negative = sum(len(r.get('negative_topics', [])) for r in all_results)
        
        print(f"\nTotal extracted:")
        print(f"  • Positive topics: {total_positive}")
        print(f"  • Negative topics: {total_negative}")
        print(f"  • Grand total: {total_positive + total_negative}")
        
        for r in all_results:
            print(f"\n{r['asin']}:")
            print(f"  ✅ Positive: {len(r.get('positive_topics', []))}")
            print(f"  ❌ Negative: {len(r.get('negative_topics', []))}")
        
        input("\n👀 Press Enter to close browser...")
        self.driver.quit()

def main():
    extractor = FinalWorkingExtractorV2()
    extractor.run()

if __name__ == "__main__":
    main()
