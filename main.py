import requests
import selectorlib
import time
import sqlite3

url = "https://programmer100.pythonanywhere.com/tours/"


def scrape(page_url: str) -> str:
    """
    Scrape the source HTML from the URL
    """

    response = requests.get(page_url)
    source_html = response.text

    return source_html


def extract_data(html_content: str) -> str:
    """
    Extract the content of element defined in extract.yaml
    """

    extractor = selectorlib.Extractor.from_yaml_file("extract.yaml")
    value = extractor.extract(html_content)["tours"]
    return value


def send_email() -> None:
    """
    Sends and email
    """
    print("Email was sent!")
    # Not set up to actually send emails for ease as this is not the topic of learning for this app


def data_to_dict(data_str: str) -> dict:
    row = data_str.split(",")
    row = [item.strip() for item in row]
    data_dict = {"band": row[0], "city": row[1], "date": row[2]}

    return data_dict


def create_db_cursor(database_filename: str) -> tuple[sqlite3.Connection, sqlite3.Cursor]:
    db_connection = sqlite3.connect(database_filename)
    db_cursor = db_connection.cursor()

    return db_connection, db_cursor


def store_data(db_connection: sqlite3.Connection, db_cursor: sqlite3.Cursor, data_dict: dict) -> None:
    try:
        db_cursor.execute(
            f"""INSERT INTO events ( 'band', 'city', 'date' ) VALUES ( '{data_dict["band"]}', '{data_dict["city"]}', '{data_dict["date"]}' )""")
        db_connection.commit()
        print("Successfully created event!")
    except ():
        print("Failed to create event!")


def row_exists(db_cursor: sqlite3.Cursor, data_dict: dict) -> bool:
    db_cursor.execute(f"""
        SELECT
            *
        FROM
            events
        WHERE
            [band] = '{data_dict["band"]}'
                AND
            [city] = '{data_dict["city"]}'
                AND
            [date] = '{data_dict["date"]}'    
    """)
    result = db_cursor.fetchall()
    if result != []:
        return True
    else:
        return False


def wipe_db(db_connection: sqlite3.Connection, db_cursor: sqlite3.Cursor):
    db_cursor.execute("""
        DELETE
        FROM
            events
    """)
    db_connection.commit()
    print("Database wiped!")


if __name__ == "__main__":
    db_connection, db_cursor = create_db_cursor("data.db")
    clear_db = input("Would you like to clear the db? (y/n) - ")
    if clear_db == "y":
        wipe_db(db_connection, db_cursor)

    start_prog = input("Start programme? (y/n) - ")
    if start_prog == "y":
        while True:
            scraped_data = scrape(url)
            extracted_data = extract_data(scraped_data)
            print(extracted_data)

            if extracted_data != "No upcoming tours":
                data_row = data_to_dict(extracted_data)

                if not row_exists(db_cursor, data_row):
                    store_data(db_connection, db_cursor, data_row)
                    send_email()

            time.sleep(2)
