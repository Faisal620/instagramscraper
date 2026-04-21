from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
import pandas as pd


class InstagramHashtagScraper:
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.driver = webdriver.Chrome()
        self.data = []


    def login(self):
        driver = self.driver
        driver.get("https://www.instagram.com/accounts/login/")

        time.sleep(5)  # allow page to load

        try:
            username_input = driver.find_element(By.NAME, "username")
            password_input = driver.find_element(By.NAME, "password")

            username_input.send_keys(self.username)
            password_input.send_keys(self.password)
            password_input.send_keys(Keys.RETURN)

            time.sleep(7)  # wait for login to complete

            print("[INFO] Login successful")

        except Exception as e:
            print("[ERROR] Login failed:", e)


    def scrape_hashtag(self, hashtag, scrolls=5):
        driver = self.driver
        driver.get(f"https://www.instagram.com/explore/tags/{hashtag}/")

        time.sleep(5)

        post_links = set()

        # Scroll and collect post URLs
        for _ in range(scrolls):
            links = driver.find_elements(By.TAG_NAME, "a")

            for link in links:
                url = link.get_attribute("href")
                if url and "/p/" in url:
                    post_links.add(url)

            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)

        print(f"[INFO] Found {len(post_links)} posts for #{hashtag}")

        # Visit each post
        for url in post_links:
            self.scrape_post(url)


    def scrape_post(self, url):
        driver = self.driver
        driver.get(url)

        time.sleep(3)

        try:
            username = driver.find_element(By.XPATH, "//header//a").text
        except:
            username = None

        try:
            caption = driver.find_element(By.XPATH, "//div[@role='dialog']//span").text
        except:
            caption = None

        self.data.append({
            "url": url,
            "username": username,
            "caption": caption
        })

        print("[SCRAPED]", url)


    def save_data(self):
        df = pd.DataFrame(self.data)
        df.to_csv("instagram_data.csv", index=False)
        print("[INFO] Data saved to instagram_data.csv")


    def close(self):
        self.driver.quit()

if __name__ == "__main__":

    username = input("Instagram username: ")
    password = input("Instagram password: ")

    bot = InstagramHashtagScraper(username, password)

    bot.login()

    hashtags = ["python", "coding", "technology"]

    for tag in hashtags:
        print(f"\n[INFO] Scraping hashtag: #{tag}")
        bot.scrape_hashtag(tag)

    bot.save_data()
    bot.close()