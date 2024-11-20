import requests
from bs4 import BeautifulSoup
import time
import os
from itertools import count
from urllib.parse import urlparse, parse_qs
import json


class MetadataRetrieval:

    def __init__(self, base_url, item_url):
        self.base_url = base_url
        self.item_url = item_url

    def get_page_soup(self, url):
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return BeautifulSoup(response.text, 'html.parser')

    def extract_lowell_metadata(self, scrapeme_list, item_url):
        soup = self.get_page_soup(item_url)
        metadata = {}
        title_element = soup.find('h1')
        # remove unnecessary quotes (for json loads)
        if title_element:
            title_cleaned = title_element.text.strip('"')
            metadata['Title'] = title_cleaned
        else:
            metadata['Title'] = "Not available"

        for topic in scrapeme_list:
            field_element = soup.find('div', id=f'dublin-core-{topic}')
            if field_element:
                value_element = field_element.find('div', class_='element-text')



                #-------------------------------------------------------------------------------------------------
                # have to edit this as sometimes when for for example creator there are multiple and are sepreated by<br> and 
                # i would need to fix that so i can retireve all authors 

                # i think only the observation logs ar efomratted with br and the other ones are just multiple divs - was correct soo maybe i identify based on the metdata 
                # and then have a seperate emthod for extarcting all the info for log books, but for the tradiitonal route i just need to deal with multiple 
                # dvis when multiple entires exist 
                # if value_element == "Observation notes": or use is in as there might be multiple? 
                #     # then i wan to implement the logbook logic for extracting all chars 
                # else ( if its yathing else):
                # implement the logic of being able to retrive multiple things not jsu the first item with the div logic 
                #---------------------------------------------------------------------------------------------------



                raw_text = value_element.text.strip() if value_element else "Not available"
                metadata[topic.capitalize()] = raw_text
            else:
                metadata[topic.capitalize()] = "Not available"

        # Extract PDF viewer URL from iframe and get the direct PDF link
        iframe = soup.find('iframe', src=True)
        if iframe:
            viewer_url = iframe['src']
            parsed_url = urlparse(viewer_url)
            direct_pdf_url = parse_qs(parsed_url.query).get('file', [None])[0]  # Extract the 'file' param
            metadata['pdf_url'] = direct_pdf_url

        # Process all metadata fields at the end
        try:
            metadata = json.loads(json.dumps(metadata))
        except json.JSONDecodeError:
            pass  # Skip if fails
        return metadata

    def scrape_items(self):
        all_metadata = {}
        # download_counter = count(start=1)

        # traversing through all their posted items on their web, item by item
        for page_num in range(1, 162):
            page_url = f"{self.base_url}?page={page_num}"
            soup = self.get_page_soup(page_url)
            items = soup.find_all('div', class_="single-line item record")
            for item in items:
                # if next(download_counter) > max_items:
                #     return all_metadata
                title_tag = item.find('h4')
                item_link = title_tag.find('a', href=True)['href'] if title_tag else None
                item_url = f"{self.item_url}{item_link}" if item_link else None
                if item_url:
                    metadata = self.extract_lowell_metadata(item_url)
                    identifier = metadata.get("Identifier", "unknown")
                    # making the identifier the key for every catalog 
                    all_metadata[identifier] = metadata
        return all_metadata


class Download:
    def __init__(self, folder):
        self.folder = folder

    def ensure_folder_exists(self):
        if not os.path.exists(self.folder):
            os.makedirs(self.folder)

    def download_pdf(self, pdf_url, identifier="document"):
        self.ensure_folder_exists()
        pdf_path = os.path.join(self.folder, f"{identifier}.pdf")

        if os.path.exists(pdf_path):
            print(f"PDF already exists: {pdf_path}, skipping download.")
            return pdf_path

        response = requests.get(pdf_url)
        if response.status_code == 200:
            with open(pdf_path, 'wb') as file:
                file.write(response.content)
            print(f"PDF saved: {pdf_path}")
            return pdf_path
        else:
            print(f"Failed to download PDF: {pdf_url}")
            return None
        
class Scraper:
    def __init__(self, base_url, item_base_url, download_folder, scrapeme_list):
        self.metadata_getter = MetadataRetrieval(base_url, item_base_url)
        self.downloader = Download(download_folder)
        self.scrapeme_list = scrapeme_list

    def scrape_and_download(self, max_items_to_download=2):
        all_metadata = {}
        download_counter = count()
        # Traverse all pages on lowell web
        for page_num in range(1, 162):  
            page_url = f"{self.metadata_getter.base_url}?page={page_num}"
            soup = self.metadata_getter.get_page_soup(page_url)
            items = soup.find_all('div', class_="single-line item record")
            for item in items:
                if next(download_counter) > max_items_to_download:
                    print("Reached download limit.")
                    return all_metadata  
                # Extract item details
                title_tag = item.find('h4')
                item_link = title_tag.find('a', href=True)['href'] if title_tag else None
                item_url = f"{self.metadata_getter.item_url}{item_link}" if item_link else None
                if item_url:
                    metadata = self.metadata_getter.extract_lowell_metadata(self.scrapeme_list, item_url)
                    identifier = metadata.get("Identifier", f"document_{next(download_counter)}")
                    all_metadata[identifier] = metadata
                    # Download the PDF if a valid URL is found
                    pdf_url = metadata.get('pdf_url')
                    if pdf_url:
                        self.downloader.download_pdf(pdf_url, identifier)
                    time.sleep(1)
        return all_metadata


# testing:

# def main():
#     BASE_URL = "https://collectionslowellobservatory.omeka.net/items/browse"
#     ITEM_BASE_URL = "https://collectionslowellobservatory.omeka.net"
#     DOWNLOAD_FOLDER = "lowell_downloads"
#     SCRAPEME_LIST = ['subject', 'description', 'creator', 'date', 'format', 'language', 'type', 'identifier']

#     scraper = Scraper(BASE_URL, ITEM_BASE_URL, DOWNLOAD_FOLDER, SCRAPEME_LIST)
#     metadata = scraper.scrape_and_download(max_items_to_download=2)
#     print(metadata)


# main()
