from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
import time
import time
import random
import csv
import os
import undetected_chromedriver as uc
import random
import time
from fake_useragent import UserAgent


def open_browser(url):
    print("Initializing stealthy Chrome...")

    # 1. Initialize fake_useragent
    # Pro-tip: You can tell it to only give you desktop OS strings so you don't accidentally get a mobile view!
    ua = UserAgent(os=['windows', 'macos', 'linux'])
    
    # 2. Get a random Chrome User-Agent directly
    random_ua = ua.chrome
    print(f"Using User-Agent: {random_ua}")
    
    # 3. Set up Chrome options
    options = uc.ChromeOptions()
    options.add_argument(f'--user-agent={random_ua}')
    
    # Extra stealth and stability arguments
    options.add_argument('--disable-popup-blocking')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    try:
        # 4. Initialize undetected_chromedriver instead of standard webdriver
        driver = uc.Chrome(options=options)
        
        # Open the webpage
        print(f"Opening {url}...")
        driver.get(url)
        
        # Maximize the window
        driver.maximize_window()
        
        # Pause execution to view the page and let background scripts load
        time.sleep(5)
        print("Page loaded successfully!")
        
        return driver
        
    except Exception as e:
        print(f"An error occurred while opening the browser: {e}")
        return None

def close_popup(driver):
    print("Checking for popups...")
    try:
        # This is a common XPath for LinkedIn's modal dismiss button.
        # Note: LinkedIn changes their code often, so this might need updating later!
        xpath = '//button[@aria-label="Dismiss" and @data-tracking-control-name="public_jobs_contextual-sign-in-modal_modal_dismiss"]'
        
        # Look for the close button
        close_buttons = driver.find_elements(By.XPATH, xpath)
        
        if len(close_buttons) > 0:
            print("Popup found! Closing it...")
            # We use JavaScript to click it in case another invisible element is overlapping it
            driver.execute_script("arguments[0].click();", close_buttons[0])
            
            # Give the page a second to register the popup closing
            time.sleep(2) 
        else:
            print("No popup appeared.")
            
        return driver
        
    except Exception as e:
        print(f"An error occurred while trying to close the popup: {e}")
        return driver


def click_random_blank_space(driver):
    print("Performing a random human-like background click...")
    try:
        xpath = '//div[@class="base-serp-page"]'
        container = driver.find_element(By.XPATH, xpath)
        
        width = container.size['width']
        height = container.size['height']
        
        random_x = random.randint(50, width - 50)
        random_y = random.randint(50, min(height, 800)) 
        
        actions = ActionChains(driver)
        actions.move_to_element_with_offset(container, random_x, random_y).click().perform()
        
        print(f"  -> Randomly clicked at coordinates (X: {random_x}, Y: {random_y})")
        time.sleep(random.uniform(0.5, 1.5)) 
        
        return driver
    except Exception as e:
        print(f"Failed to perform random click: {e}")
        return driver
    

def enter_job_search(driver, job_title, location):
    print(f"Entering search for '{job_title}' in '{location}'...")
    try:
        # 1. Locate and fill the Job Title field
        job_input = driver.find_element(By.ID, 'job-search-bar-keywords')
        job_input.click() 
        time.sleep(0.5)
        job_input.clear()
        job_input.send_keys(job_title)
        
        # 2. Locate and fill the Location field
        loc_input = driver.find_element(By.ID, 'job-search-bar-location')
        loc_input.click()
        time.sleep(0.5)
        
        # Robustly clear the location field
        loc_input.clear()
        driver.execute_script("arguments[0].value = '';", loc_input) # JS fallback clear
        time.sleep(0.5)
        
        # Type the new location
        loc_input.send_keys(location)
        
        # Wait a bit longer for the dropdown to render properly
        time.sleep(3)
        
        # # --- THE FIX: Explicitly click suggestion & clear geoId ---
        # try:
        #     # Target the exact first item in the location dropdown list
        #     first_suggestion = driver.find_element(By.XPATH, '//ul[@id="job-search-bar-location-typeahead-list"]/li[1]')
        #     # Use JS click to bypass any overlapping invisible elements
        #     driver.execute_script("arguments[0].click();", first_suggestion)
        #     print("Successfully clicked the location suggestion!")
        # except Exception:
        #     print("Dropdown didn't appear. Forcing LinkedIn to accept raw text...")
        #     pass
            
        # PRO-TIP: We clear the hidden geoId value. If it's empty, LinkedIn MUST use your typed text!
        driver.execute_script("let geo = document.querySelector('input[name=\"geoId\"]'); if(geo) geo.value = '';")
        time.sleep(1)
        # ----------------------------------------------------------

        # --- NEW STEALTH ACTION ---
        # Perform the random click before hitting the search button
        driver = click_random_blank_space(driver)
        time.sleep(1)
        
        # --- scroll down a bit to ensure the search button is in view and mimic human behavior ---
        driver.execute_script("window.scrollBy(0, 150);")   
        time.sleep(1)
        # -------------------------

        # 3. Submit the search by clicking the button
        search_button = driver.find_element(By.XPATH, '//button[@aria-label="Search" and @data-tracking-control-name="public_jobs_jobs-search-bar_base-search-bar-search-submit" and @type="submit"]')
        search_button.click()
        
        print("Search submitted successfully!")
        
        # Wait a few seconds for the new results page to load
        time.sleep(5) 
        
        return driver
        
    except Exception as e:
        print(f"An error occurred while entering the search: {e}")
        return driver


from selenium.webdriver.common.by import By
import time

def click_jobs_one_by_one(driver, job_title, location, max_jobs_to_test = 50): # Added a default limit of 3
    print("Preparing to click through job results...")
    extracted_jobs = [] 
    
    try:
        job_cards_xpath = '//*[contains(@class, "jobs-search__results-list")]/li'
        time.sleep(3)
        job_cards = driver.find_elements(By.XPATH, job_cards_xpath)
        
        if not job_cards:
            print("No jobs found to click.")
            return driver, extracted_jobs
            
        print(f"Found {len(job_cards)} jobs on the page. (Testing limit: {max_jobs_to_test})")
        
        for index, card in enumerate(job_cards):
            # --- THE BREAKPOINT ---
            # Stop the loop if we've reached our testing limit
            if index >= max_jobs_to_test:
                print(f"\n[TESTING BREAKPOINT] Reached the limit of {max_jobs_to_test} jobs. Stopping early.")
                break
            # ----------------------

            print(f"\nClicking job {index + 1} of {min(len(job_cards), max_jobs_to_test)}...")
            
            # 1. Scroll and Click
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", card)
            time.sleep(1) 
            
            try:
                clickable_area = card.find_element(By.XPATH, './/a | .//div[contains(@class, "job-search-card")]')
                clickable_area.click()
            except Exception:
                driver.execute_script("arguments[0].click();", card)
            
            # 2. Wait for the right-side panel to load
            time.sleep(3) 
            
            # click on show more button if it exists
            try:
                show_more_button = driver.find_element(By.XPATH, '//button[contains(@class, "show-more-less-html__button")]')
                if show_more_button.is_displayed():
                    show_more_button.click()
                    time.sleep(1) 
            except Exception:
                pass

            time.sleep(1)

            # 3. Extract the data!
            current_job_data = extract_job_details(driver, job_title, location)
            # print(f"  Scraped: {current_job_data['title']} | {current_job_data['company']} | {current_job_data['location']} | {current_job_data['job_posted']} | {current_job_data['applicants_count']} | Description: {current_job_data['Description']} | Seniority Level: {current_job_data['seniority_level']} | Employment Type: {current_job_data['employment_type']} | Job Function: {current_job_data['job_function']} | Industries: {current_job_data['industries']}")
            
            # Add it to our master list
            extracted_jobs.append(current_job_data)
            
        print("Finished clicking operations!")
        return driver, extracted_jobs
        
    except Exception as e:
        print(f"An error occurred while clicking jobs: {e}")
        return driver, extracted_jobs


def extract_job_details(driver, job_title, location):
    job_data = {
        "search_job_title": job_title,
        "search_location": location,
        'title': 'Not Found',
        'company': 'Not Found',
        'location': 'Not Found',
        'job_posted': 'Not Found',
        'applicants_count': 'Not Found',
        'Description': 'Not Found',
        'seniority_level': 'Not Found',
        'employment_type': 'Not Found',
        'job_function': 'Not Found',
        'industries': 'Not Found',
        'URL': 'Not Found'
    }
    
    # --- NEW HELPER FUNCTION ---
    # This ensures we only grab text from the job panel currently visible on screen!
    def get_visible_text(xpath):
        elements = driver.find_elements(By.XPATH, xpath)
        for el in elements:
            if el.is_displayed(): # Only return text if the element is visible!
                return el.text.strip()
        return "Not Found"

    try:
        # Use our new helper function for the standard fields
        job_data['title'] = get_visible_text('//h2[contains(@class, "topcard__title")]')
        job_data['company'] = get_visible_text('//a[contains(@class, "topcard__org-name-link")]')
        job_data['location'] = get_visible_text('//span[contains(@class, "topcard__flavor--bullet")]')
        job_data['job_posted'] = get_visible_text('//span[contains(@class, "posted-time-ago__text")]')
        job_data['applicants_count'] = get_visible_text('//figcaption[contains(@class, "num-applicants__caption")]')
        job_data['Description'] = get_visible_text('//div[contains(@class, "show-more-less-html__markup")]')
        job_data['URL'] = driver.current_url
        
        # 7. Extract the 4 Job Criteria Categories
        criteria_items = driver.find_elements(By.XPATH, '//li[contains(@class, "description__job-criteria-item")]')
        
        for item in criteria_items:
            # Check if this specific criteria item is actually visible on screen
            if item.is_displayed():
                try:
                    header = item.find_element(By.XPATH, './/h3[contains(@class, "description__job-criteria-subheader")]').text.strip()
                    value = item.find_element(By.XPATH, './/span[contains(@class, "description__job-criteria-text")]').text.strip()
                    
                    if "Seniority level" in header:
                        job_data['seniority_level'] = value
                    elif "Employment type" in header:
                        job_data['employment_type'] = value
                    elif "Job function" in header:
                        job_data['job_function'] = value
                    elif "Industries" in header:
                        job_data['industries'] = value
                except:
                    continue
            
        return job_data

    except Exception as e:
        print(f"An error occurred while extracting job details: {e}")
        return job_data
        
def save_Data_to_CSV(data, filename='linkedin_jobs.csv'):
    if not data:
        print("No data to save.")
        return
    
    keys = data[0].keys()  # Get the column names from the first dictionary
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as output_file:
            dict_writer = csv.DictWriter(output_file, fieldnames=keys)
            dict_writer.writeheader()
            dict_writer.writerows(data)
        print(f"Data successfully saved to {filename}!")
    except Exception as e:
        print(f"An error occurred while saving to CSV: {e}")

def main():
    try:
        url = 'https://www.linkedin.com/jobs/search?trk=guest_homepage-basic_guest_nav_menu_jobs'
        driver = open_browser(url)
        
        # Wait a moment to see if a popup triggers
        time.sleep(3) 
        
        # Attempt to close the popup
        driver = close_popup(driver)

        # Define your search parameters
        target_role = 'python automation engineer'
        target_location = 'India'
        
        # Run the search
        driver = enter_job_search(driver, target_role, target_location)
        time.sleep(2)

        # Call the new clicking function
        driver, extracted_jobs = click_jobs_one_by_one(driver, target_role, target_location)

        save_Data_to_CSV(extracted_jobs, filename='linkedin_jobs.csv')

        

    except Exception as e:
        print(f"An error occurred in main: {e}")
    finally:
        if 'driver' in locals():
            driver.quit()
            print("Browser closed.")

if __name__ == "__main__":
    main()