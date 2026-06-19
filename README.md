# Music Tracker🎶🎧
### Video Demo: [Youtube Link](https://youtu.be/ENWNW1qtBdc?si=TEPmuAR4p-PPfud1)
### Description: 
> Music Tracker is a console based python application that allows users to search for songs, view details, and save their favourite tracks for later in a local database.
> 
> This application uses the iTunes search API to fetch song data and SQLite to store favorite songs locally.

### How it works:
When you run project.py , it greets you with this menu.
<pre>
    "1. Search song by title"
    "2. Search song by artist"
    "3. See favorite songs"
    "4. Delete song from favourites"
    "5. Exit"
</pre>

Each option is handled inside a while loop, which keeps the loop running until the user chooses to exit the program.

### Searching for songs
When the user chooses option one or two, they are asked to input the song title or the name of the artist respectively, and once the user has provided an input
```python
get_info_from_api(name)
``` 
function is called, to which the user input is passed as an argument.

This function sends a request to Itunes API,
```python
url = f"https://itunes.apple.com/search?term={name}&media=music&entity=song"
response = requests.get(url)
```
and after handling errors, if a JSON is returned, it then get turned into a list of dictionaries, where each song includes:
- Title
- Artist
- Album
- Release Date (extracted using regular expressions)
- Genre
- A link to the song on iTunes

Then that dictionary gets passed into this function,
```python
def show_info(database):
    print(tabulate(database, headers="keys", tablefmt="fancy_grid"))
```
which prints that dictionary in a more user friendly way using the tabulate library.

### Saving a song as favorite
After a user search a song , either using the song title or the artist name, then they are asked if they want to save one of the results into their favourite songs database.
if the answer is yes, the user is asked to pick the song id they want to save. If that id exists, then the below function is called.

```python
save_to_song_database(song)
```
The song id that user picked gets passed into this function as an argument. Here this function creates a SQLite table called **song_database.db**, if it doesn't already exist.

```python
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
```
The song details are then inserted and saved permanently.

```python
cursor.execute("INSERT INTO songs (title,artist,album,date,genre,link) VALUES (:title, :artist, :album, :date, :genre, :link)", song)
```

### Viewing favourite songs

Choosing option 3 in the main menu calls this function:
```
show_favourites_table()
```
which checks if the song_database.db file exists. If so it will execute a SQLite command and show the user their favourite songs, using the tabulate library to print the results in a way that's easier to read.

```python
    cursor.execute("SELECT * FROM songs")
    songs = cursor.fetchall()
    headers = ["id", "title", "artist", "album", "date", "genre", "link"]
    print(tabulate(songs, headers=headers, tablefmt="fancy_grid"))
```

If the database doen not exists, then the below message is printed, informing the user.
```python
print("You don't have any favourite songs yet.")
```

### Delete from favourites
If a user want to remove a song from their favourites, then they can do so by choosing the fourth option in the main menu, which calls this function.
```python
delete_from_favourite():
```
After checking whether the song_database.db exists, the user is asked to choose the id of the song they want to delete. If that id exists, then this line gets run,
```python
    cursor.execute("DELETE FROM songs WHERE id = ?", (delete_id,))
    connect.commit()
    print("Song was deleted successfully.💖")
```

## Conclution
This project combines what I learned from CS50P -> Error handling, Using third party libraries , Regular expressions and much more to make a simple yet functional program that you can use to look up details about your favourite songs, anytime you want.





