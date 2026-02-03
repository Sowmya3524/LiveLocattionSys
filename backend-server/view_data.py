"""
Script to view all users and their location data from the database
"""
import sqlite3
from datetime import datetime

conn = sqlite3.connect('database.sqlite')
cursor = conn.cursor()

print("=" * 80)
print("                         USERS TABLE (Login Details)")
print("=" * 80)
print("Note: Passwords are stored HASHED (encrypted) for security\n")

cursor.execute('SELECT id, email, password, created_at FROM users')
users = cursor.fetchall()

for user in users:
    print(f"User ID:    {user[0]}")
    print(f"Email:      {user[1]}")
    print(f"Password:   {user[2][:20]}... (hashed)")
    print(f"Created:    {user[3]}")
    print("-" * 40)

print()
print("=" * 80)
print("                      LOCATIONS TABLE (Live Location Data)")
print("=" * 80)

cursor.execute('''
    SELECT u.email, l.latitude, l.longitude, l.timestamp, l.accuracy, l.speed, l.created_at
    FROM locations l
    JOIN users u ON l.user_id = u.id
    ORDER BY l.timestamp DESC
    LIMIT 20
''')
locations = cursor.fetchall()

if locations:
    for loc in locations:
        try:
            time_str = datetime.fromtimestamp(loc[3]/1000).strftime('%Y-%m-%d %H:%M:%S')
        except:
            time_str = str(loc[3])
        
        print(f"Email:      {loc[0]}")
        print(f"Latitude:   {loc[1]}")
        print(f"Longitude:  {loc[2]}")
        print(f"Time:       {time_str}")
        print(f"Accuracy:   {loc[4]} meters")
        print(f"Speed:      {loc[5]} m/s")
        print("-" * 40)
else:
    print("\nNo location data recorded yet.")
    print("Location data will appear here when the app starts tracking.")

conn.close()
print("\nDone!")
