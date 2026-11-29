import requests
import selectorlib
import time

url = "https://programmer100.pythonanywhere.com/tours/"

def scrape( page_url: str ) -> str:
    """
    Scrape the source HTML from the URL
    """
    
    response = requests.get( page_url )
    source_html = response.text

    return source_html

def extract_data( html_content: str ) -> str:
    """
    Extract the content of element defined in extract.yaml
    """
    
    extractor = selectorlib.Extractor.from_yaml_file( "extract.yaml" )
    value = extractor.extract( html_content )[ "tours" ]
    return value

def send_email() -> None:
    print("Email was sent!")
    # Not set up to actually send emails for ease as this is not the topic of learning for this app
    
def store_data(data_row: str) -> None:
    with open("data.txt", "a") as datafile:
        datafile.write(data_row + "\n")
        
def row_exists(data_row) -> bool:
    with open("data.txt", "r") as datafile:
        data = datafile.read()
        if data_row in data:
            return True
        else:
            return False
        
def init_datafile() -> None:
    with open("data.txt", "a") as datafile:
            datafile.write("")

if __name__ == "__main__":
    while True:
        init_datafile()
        scraped_data = scrape( url ) 
        extracted_data = extract_data( scraped_data )
        print( extracted_data )
        if extracted_data != "No upcoming tours" and not row_exists(extracted_data):
            store_data(extracted_data)
            send_email()
        time.sleep(2)


