from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import sys

def main():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1200,900")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    try:
        base = "http://127.0.0.1:8001"
        quiz_url = base + "/pages/quiz.html"
        driver.get(quiz_url)

        wait = WebDriverWait(driver, 10)
        # Wait for form present
        wait.until(EC.presence_of_element_located((By.ID, "predictForm")))

        # Fill form fields
        data = {
            'age': '50',
            'gender': 'male',
            'pulse_rate': '80',
            'systolic_bp': '135',
            'diastolic_bp': '87',
            'glucose': '17.04',
            'height': '168',
            'weight': '67.8',
            # leave bmi empty to test auto-fill
            'family_diabetes': '0',
            'hypertensive': '0',
            'family_hypertension': '0',
            'cardiovascular_disease': '0',
            'stroke': '0'
        }

        for name, val in data.items():
            el = driver.find_element(By.NAME, name)
            el.clear()
            el.send_keys(val)

        # Submit
        btn = driver.find_element(By.ID, "btnPredict")
        btn.click()

        # Wait for navigation to result.html
        try:
            wait.until(EC.url_contains("result.html"))
        except Exception:
            # fallback: wait for label element
            wait.until(EC.presence_of_element_located((By.ID, "label")))

        time.sleep(0.5)
        label = driver.find_element(By.ID, "label").text
        prob = driver.find_element(By.ID, "probText").text
        print("TEST OK: navigated to result page; label=", label, "prob=", prob)
        return 0
    except Exception as e:
        import traceback
        traceback.print_exc()
        return 2
    finally:
        try:
            driver.quit()
        except Exception:
            pass

if __name__ == '__main__':
    sys.exit(main())
