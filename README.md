# 🕵️‍♂️ LinkedIn Stealth Job Scraper

This project is a Python-based web scraping system designed to extract **highly detailed job postings from LinkedIn** without requiring a user account.  
It follows a **stealth-first scraping approach**, utilizing **undetected-chromedriver** and **human-like interaction simulation** to efficiently collect structured data while bypassing LinkedIn's aggressive anti-bot and login-wall mechanisms.

The scraper is built with **resilience, anti-detection, and data completeness** in mind.

---

## 📌 Key Highlights

- Account-less scraping (Guest browsing mode)
- Advanced anti-bot mitigation (Undetected ChromeDriver & User-Agent rotation)
- Human-like interaction simulation (Randomized clicks, scrolling, and typing)
- Dynamic overlay and popup handling (Login walls, cookie banners)
- Hidden element bypass (geoId forced overwrite for accurate location search)
- Real-time incremental CSV storage

---

## 🧩 Scraping Architecture Overview

The scraping workflow is executed in a **single, robust pipeline** that handles everything from browser initialization to data persistence.

### ⚙️ The Execution Pipeline
1. **Stealth Initialization**: Launches a patched Chrome browser with rotated desktop User-Agents.
2. **Environment Setup**: Navigates to the LinkedIn Jobs portal and dynamically neutralizes login/cookie popups.
3. **Search Execution**: Inputs job title and location, explicitly overriding LinkedIn's hidden `geoId` parameters to ensure accurate geographical targeting.
4. **Data Harvesting**: Iterates through job cards, utilizing visibility checks and JavaScript-injected clicks to bypass UI overlays.
5. **Data Structuring**: Parses semi-structured HTML to extract 11 unique data points per job.

---

## 🧱 Workflow Breakdown

**Main Script:** `main.py`

### 1. Pre-Search Navigation
- Opens `https://www.linkedin.com/jobs/search`
- Scans for and forcefully dismisses the `public_jobs_contextual-sign-in-modal` using precise XPath and JS execution.

### 2. Search Injection & geoId Bypass
- Inputs the target Role (e.g., *Python Automation Engineer*).
- Inputs the target Location (e.g., *India*).
- **Crucial Step**: Uses JavaScript to clear the hidden `<input name="geoId">` element. This forces LinkedIn's backend to process the raw text location instead of defaulting to IP-based locations.
- Performs a randomized "hesitation" background click before submitting the search.

### 3. Extraction & UI Parsing
- Waits for the dynamic Single Page Application (SPA) to render the job list.
- Scrolls individual job cards into the viewport to trigger lazy-loaded elements.
- Clicks the card to load the right-hand details panel.
- Validates that elements are `is_displayed()` before extraction to prevent grabbing hidden/stale data from previous clicks.

---

## 💾 Output Files

| File Name | Description |
|---------|------------|
| `linkedin_jobs.csv` | The master dataset containing all extracted job information, structured with headers. |

---

## 🛡️ Anti-Bot & Evasion Techniques

LinkedIn employs strict rate-limiting and bot-detection. This scraper utilizes:

- **Undetected ChromeDriver**: Patches browser binaries to remove standard Selenium WebDriver fingerprints.
- **Dynamic User-Agents**: Uses `fake_useragent` restricted to modern Desktop OS strings (Windows, macOS, Linux) to prevent mobile/desktop mismatch flags.
- **Human Jitter & Delays**: Uses `time.sleep()` combined with `random.uniform()` for natural pauses between keystrokes and clicks.
- **Randomized Background Clicks**: Executes random `ActionChains` coordinate clicks in the `base-serp-page` container to mimic idle human behavior.
- **Smooth Viewport Scrolling**: Scrolls specific target elements into the center of the screen before interacting.

---

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.8+
- Google Chrome browser installed locally

### Install Dependencies

Create a `requirements.txt` file or install directly via pip:
```bash
pip install selenium undetected-chromedriver fake-useragent
```
---

## ▶️ Usage

1. Open `main.py` in your preferred text editor or IDE.
2. Scroll to the `main()` function at the bottom to configure your search parameters:
   ```python
   target_role = 'python automation engineer'
   target_location = 'India'
   ```

## 📊 Data Fields Captured

For every successfully scraped job, the script extracts the following data points and saves them into the CSV file:

### Core Job Details
- **`search_job_title`**: The target role you searched for (Reference).
- **`search_location`**: The target location you searched for (Reference).
- **`title`**: The actual title of the job posting.
- **`company`**: The name of the hiring company.
- **`location`**: The specific location of the job.
- **`URL`**: The direct, shareable link to the job posting.

### Job Metadata
- **`job_posted`**: How long ago the job was posted (e.g., "5 days ago", "3 hours ago").
- **`applicants_count`**: The current number of applicants (e.g., "Over 200 applicants", "Be among the first 25 applicants").
- **`seniority_level`**: The career level required (e.g., "Mid-Senior level", "Entry level").
- **`employment_type`**: The type of employment (e.g., "Full-time", "Contract").
- **`job_function`**: The department or function (e.g., "Engineering", "Information Technology").
- **`industries`**: The sector the company operates in (e.g., "Software Development").

---
### Full Description
- **`Description`**: The complete, raw text of the job description body, with all HTML tags cleanly stripped for readability.


## ⚠️ Disclaimer

This project is intended for **educational and research purposes only**. 

Automated web scraping of LinkedIn without explicit authorization violates their Terms of Service. The creator of this script is not responsible for any account restrictions, IP bans, legal repercussions, or damages resulting from the use or misuse of this code. 

If you choose to use this scraper, please do so responsibly, implement appropriate rate-limiting, and ensure your actions comply with all applicable local laws and website policies.
