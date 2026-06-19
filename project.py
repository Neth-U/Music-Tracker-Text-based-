#libraries
import requests
import re
import sqlite3
import os
from tabulate import tabulate

#global variables
is_running = True

def main():
    #display menu
    print("Welcome to Music Tracker🎶🎧")

    while is_running:
        display_menu()


def display_menu():
    print("1. Search song by title")
    print("2. Search song by artist")
    print("3. See favorite songs")
    print("4. Delete song from favourites")
    print("5. Exit")

    #get user input
    user_choice = input("Enter your choice: ")


    if user_choice == "1":
        title = input("Enter song title: ").lower().strip().replace(" ", "+")
        info = get_info_from_api(title)
        #Check if api returned something
        if not info:
            return

        show_info(info)
        save_as_favourite(info)

    elif user_choice == "2":
        artist = input("Enter artist name: ").lower().strip().replace(" ", "+")
        info = get_info_from_api(artist)
        # Check if api returned something
        if not info:
            return

        show_info(info)
        save_as_favourite(info)

    elif user_choice == "3":
        #show favorites
        show_favourites_table()

    elif user_choice == "4":
        #delete from favourites
        delete_from_favourite()

    elif user_choice == "5":
        #exit
        print("Goodbye👋")
        global is_running
        is_running = False

    else:
        print("Invalid choice. Please try again.")

def get_info_from_api(name):
    url = f"https://itunes.apple.com/search?term={name}&media=music&entity=song"
    try:
        response = requests.get(url)

        if response.status_code != 200:
            #current loop closes without programme exiting
            return

        song_data = response.json()
        song_data = song_data["results"]

        #put data in a dictionary
        database = []

        for index, song in enumerate(song_data):
            #get date
            date = re.search(r"(\d{4}-\d{2}-\d{2})", song['releaseDate'])
            date = date.group(1)

            database.append({"id":index + 1,
                             "title": song["trackName"],
                             "artist": song["artistName"],
                             "album": song["collectionName"],
                             "date": date,
                             "genre": song["primaryGenreName"],
                             "link": song["trackViewUrl"]})

        return database

    except Exception as e:
        print("Something went wrong. Please try again.")
        return None

def show_info(database):
    print(tabulate(database, headers="keys", tablefmt="fancy_grid"))

def save_as_favourite(database):
    while True:
        user_choice = input("Save as favourite? y/n: ").lower().strip()

        if user_choice in ("y", "yes"):
            song_id = get_int("Enter the id of the song you want to save: ")

            #check if id is in the database
            if len(database) < song_id or song_id < 1:
                print("Sorry, the id you entered is invalid. Please try again.")
                continue

            #get the song info
            song = database[song_id-1]

            #put song in to the sqlite database
            save_to_song_database(song)

            print("Song saved successfully!💖")

        elif user_choice in ("n", "no"):
            break

        else:
            print("Invalid choice. Please try again.")

def save_to_song_database(song):
    #connect sqlite
    connect = sqlite3.connect("song_database.db")
    cursor = connect.cursor()

    #create a table if it doesn't exist already
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS songs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        artist TEXT,
        album TEXT,
        date TEXT,
        genre TEXT,
        link TEXT)
    """)

    #put the song into the table
    cursor.execute("INSERT INTO songs (title,artist,album,date,genre,link) VALUES (:title, :artist, :album, :date, :genre, :link)", song)
    connect.commit()
    #close sqlite database at the end
    connect.close()

def show_favourites_table():
    #check if a song_database exists
    path = "song_database.db"
    if not os.path.exists(path):
        print("You don't have any favourite songs yet.")
        return

    #connect to the song_database
    connect = sqlite3.connect(path)
    cursor = connect.cursor()

    cursor.execute("SELECT * FROM songs")
    songs = cursor.fetchall()
    headers = ["id", "title", "artist", "album", "date", "genre", "link"]
    print(tabulate(songs, headers=headers, tablefmt="fancy_grid"))

    #close song_database
    connect.close()

def delete_from_favourite():
    # check if a song_database exists
    path = "song_database.db"
    if not os.path.exists(path):
        print("You don't have any favourite songs yet.")
        return

    delete_id = get_int("Enter the id of the song you want to delete: ")

    #connect with the song_db
    connect = sqlite3.connect("song_database.db")
    cursor = connect.cursor()

    #see if the song id is in database
    cursor.execute("SELECT * FROM songs WHERE id = ?", (delete_id,))
    delete_song = cursor.fetchone()

    if not delete_song:
        print("Sorry, the id you entered is invalid. Please try again.")

    else:
        cursor.execute("DELETE FROM songs WHERE id = ?", (delete_id,))
        connect.commit()
        print("Song was deleted successfully.💖")

    connect.close()

def get_int(prompt):
    while True:
        num = input(prompt)
        try:
            num = int(num)
            return num
        except ValueError:
            continue


if __name__ == '__main__':
    main()
