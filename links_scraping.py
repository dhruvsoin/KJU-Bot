import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import urlparse

urls = [
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/AICTE-ATAL-FDP.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Academic-Alliances.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BCA-2021.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BCA-2023.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BCA-CLOUD_COMPUTING-2023.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BCA-IOT-2023.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BCA-Internet-of-Things.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BSC-CSEL-2021.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BSC-CSMM-2021.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BSC-DS-2023.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BSC-PHCS-2021.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BSC-PHEL-2021.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BSC-STEC-2021.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BSC-STMM-2021.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BSc-Artificial-Intelligence-Machine-Learning.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/BSc-Data-Science.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Campus-Placement.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Computer-Literacy-Program.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Conferences.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Coursera-campus.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Honeywell-CSR.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Industrial-Visits.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Learning-Level-Identification-Mechanism.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/OBE-Policy.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Outcomes.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Patent.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Process-Manual.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Programme-Matrix.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Social-Outreach-Programmes.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Society-Data-Science.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Student-Research-Forum.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/Workshop.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/achivements.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/acm-women-chapter.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/activities.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/bca-Cloud-Computing.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/bca-Cyber-Security.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/bca-analytics.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/bca.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/best_practices.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/carer_opportunity.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/computer_academy.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/computer_science.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/faculty-achivements.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/faculty.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/faculty_development_program.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/fests.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/guest_lectures.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/nptel-local-chapter.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/research.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/self-learning-material.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/value_added_certificate_courses.php",
    "https://www.kristujayanti.edu.in/academics/College-Arts-Science-Commerce/Faculty-Sciences/department-cs-ug/vission_mission_goals.php",
    "https://www.kristujayanti.edu.in/about/Academic-Committees.php",
    "https://www.kristujayanti.edu.in/about/Academic-Council.php",
    "https://www.kristujayanti.edu.in/about/Administrative-Staff-Members.php",
    "https://www.kristujayanti.edu.in/about/Code-Conduct-Policy.php",
    "https://www.kristujayanti.edu.in/about/Code-Conduct.php",
    "https://www.kristujayanti.edu.in/about/Code-Ethics.php",
    "https://www.kristujayanti.edu.in/about/E-Governance-Policy.php",
    "https://www.kristujayanti.edu.in/about/E-Governance.php",
    "https://www.kristujayanti.edu.in/about/Effective-Deployment-Perspective-Plans.php",
    "https://www.kristujayanti.edu.in/about/Finance-Accounting-Policy.php",
    "https://www.kristujayanti.edu.in/about/Finance-Committee.php",
    "https://www.kristujayanti.edu.in/about/Governing-Body.php",
    "https://www.kristujayanti.edu.in/about/IT-Policy.php",
    "https://www.kristujayanti.edu.in/about/Jayantian-Culture.php",
    "https://www.kristujayanti.edu.in/about/Performance-Based-Appraisal-System.php",
    "https://www.kristujayanti.edu.in/about/Service-Rules-Teaching-nonteaching.php",
    "https://www.kristujayanti.edu.in/about/Student-Council.php",
    "https://www.kristujayanti.edu.in/about/Third-Perspective-Plan.php",
    "https://www.kristujayanti.edu.in/about/core_values.php",
    "https://www.kristujayanti.edu.in/about/educational_philosophy.php",
    "https://www.kristujayanti.edu.in/about/founder.php",
    "https://www.kristujayanti.edu.in/about/history.php",
    "https://www.kristujayanti.edu.in/about/management-kju.php",
    "https://www.kristujayanti.edu.in/about/message.php",
    "https://www.kristujayanti.edu.in/about/milestones.php",
    "https://www.kristujayanti.edu.in/about/profile.php",
    "https://www.kristujayanti.edu.in/about/vision_mission_goals.php",
    "https://www.kristujayanti.edu.in/about/Convocation.php",
    "https://www.kristujayanti.edu.in/about/NPTEL.php",
    "https://www.kristujayanti.edu.in/about/Students-Support-Services.php",
    "https://www.kristujayanti.edu.in/about/autonomous.php",
    "https://www.kristujayanti.edu.in/about/management.php"
]

# File to store scraped data
output_file = "raw_data.txt"

# User agents to rotate through to avoid blocking
user_agents = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
]

def get_session():
    """Create a session with proper headers and settings"""
    session = requests.Session()
    session.headers.update({
        'User-Agent': random.choice(user_agents),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    })
    return session

def scrape_url(session, url, retries=3):
    """Scrape a single URL with retry logic"""
    for attempt in range(retries):
        try:
            print(f"🔍 Attempting to scrape: {url} (attempt {attempt + 1}/{retries})")
            
            # Add a random delay to avoid being blocked
            time.sleep(random.uniform(1, 3))
            
            # Update user agent for each request
            session.headers['User-Agent'] = random.choice(user_agents)
            
            # Make the request with timeout
            response = session.get(url, timeout=30)
            
            if response.status_code == 200:
                print(f"✅ Successfully fetched: {url}")
                return response
            elif response.status_code == 404:
                print(f"❌ Page not found (404): {url}")
                return None
            elif response.status_code == 403:
                print(f"🚫 Access forbidden (403): {url} - might be blocking bots")
                return None
            else:
                print(f"⚠️ HTTP {response.status_code}: {url}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                return None
                
        except requests.exceptions.Timeout:
            print(f"⏰ Timeout error for {url} (attempt {attempt + 1})")
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
        except requests.exceptions.ConnectionError as e:
            print(f"🔌 Connection error for {url}: {e}")
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
        except Exception as e:
            print(f"⚠️ Unexpected error for {url}: {e}")
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
    
    print(f"❌ Failed to scrape {url} after {retries} attempts")
    return None

def extract_content(soup):
    """Extract meaningful content from the HTML"""
    # Remove script and style elements
    for script in soup(["script", "style", "nav", "header", "footer"]):
        script.decompose()
    
    # Extract text from various content tags
    content_tags = ["p", "h1", "h2", "h3", "h4", "h5", "h6", "div", "span", "li", "td", "th"]
    text_content = []
    
    for tag in content_tags:
        elements = soup.find_all(tag)
        for element in elements:
            text = element.get_text(strip=True)
            if text and len(text) > 10:  # Only keep meaningful text
                text_content.append(text)
    
    return "\n".join(text_content)

# Main scraping logic
successful_scrapes = 0
failed_scrapes = 0

with open(output_file, "w", encoding="utf-8") as file:
    session = get_session()
    
    for i, url in enumerate(urls, 1):
        print(f"\n📊 Progress: {i}/{len(urls)} ({i/len(urls)*100:.1f}%)")
        
        # Try to scrape the URL
        response = scrape_url(session, url)
        
        if response and response.status_code == 200:
            try:
                # Parse HTML
                soup = BeautifulSoup(response.text, "html.parser")
                
                # Extract content
                content = extract_content(soup)
                
                if content.strip():
                    # Write to file
                    file.write(f"\n\n{'='*80}\n")
                    file.write(f"URL: {url}\n")
                    file.write(f"Status: {response.status_code}\n")
                    file.write(f"Content Length: {len(content)} characters\n")
                    file.write(f"{'='*80}\n\n")
                    file.write(content)
                    file.write("\n")
                    
                    successful_scrapes += 1
                    print(f"✅ Content extracted: {len(content)} characters")
                else:
                    print(f"⚠️ No meaningful content found for {url}")
                    failed_scrapes += 1
                    
            except Exception as e:
                print(f"⚠️ Error parsing content for {url}: {e}")
                failed_scrapes += 1
        else:
            failed_scrapes += 1
        
        # Flush the file to ensure data is written
        file.flush()
        
        # Add a longer delay between requests to be respectful
        if i < len(urls):
            delay = random.uniform(2, 5)
            print(f"⏳ Waiting {delay:.1f} seconds before next request...")
            time.sleep(delay)

print(f"\n🎉 Scraping complete!")
print(f"✅ Successful scrapes: {successful_scrapes}")
print(f"❌ Failed scrapes: {failed_scrapes}")
print(f"📁 Data saved in: {output_file}")
print(f"📊 Success rate: {successful_scrapes/(successful_scrapes+failed_scrapes)*100:.1f}%")
