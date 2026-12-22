# Lists and dictionaries – no sensor needed
# A list is found by position. A dictionary is found by name (its "key").
song_list = ["Last Christmas", "Wham!", 1984]
song = {"title": "Last Christmas", "artist": "Wham!", "year": 1984}

print(song_list[2])      # what's at position 2? You have to remember.
print(song["year"])      # ask for "year" by name
song["year"] = 1986      # change a value
song["chart"] = 2        # add a new key
print(song)
for key in song:         # loop over the keys
    print(key, "=", song[key])
