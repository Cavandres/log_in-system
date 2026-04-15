# I need to create a simple sytem
"""What functions does this system have these sytem have:
   register_user()
   login_user()
   hash_password()
   verify_password()
   generate_token()
   verify_token()
   """

import bcrypt
import getpass
import jwt
import datetime
import re
import random
import sqlite3

SECRET_KEY = "mysecretkey"

#Begin with hashing password using bcrypt

def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())

def verify_password(entered, hashed):
    return bcrypt.hashpw(entered.encode(), hashed)

def my_otp():
    otp = random.randint(100000,999999)
    print(f"OTP : {otp}")


def is_valid_email(email):
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9]+\.[a-zA-Z0-9-.]+$"  # ^ - beginning of a string, $ - end of a string, must contain and @
    return re.match(pattern, email) 

#generate jwt token
def my_token(username):

    payload = {
        "user":username,
        "exp":datetime.datetime.utcnow() + datetime.timedelta(minutes = 30)
    }

    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


#Verify my token
def verify_token(token):
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return decoded
    except jwt.ExpiredSignatureError:
        return "Token expired"
    except jwt.InvalidTokenError:
        return "Invalid credentials"

#password strength checker 
def check_password(password):
    if len(password)< 8:
        print("Your password is too short.")
        return False
    
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[0-9]", password):
        return False
    if not re.search(r"[!@~$%^&*()?/><,.|]", password):
        return False
    return True
    

#establish connection to sqlite3
#connect
conn = sqlite3.connect('newusers.db')
conn.row_factory = sqlite3.Row  # Enable column access by name
c = conn.cursor() # this creates an object conn.cursor which instructs the sql

#create a table
c.execute( '''CREATE TABLE IF NOT EXISTS newusers(
          id INTEGER PRIMARY KEY
          AUTOINCREMENT,
          username TEXT,
          email TEXT,
          password TEXT
          )
          ''')
#commit
conn.commit()

def register_user():
    username = input("Enter your username: ")
    password = getpass.getpass("Enter your passsword: ")
    confirm_password = getpass.getpass("Confirm your password: ")

    
    if not check_password(password):
         print("Weak password !")
         return
      
    if password != confirm_password :
        print("Password does not match! ")
        return
    
    hashed = hash_password(password)
    
    #This keeps askinhg the user input untill valid

    email = input("Enter your email: ")
    if  not is_valid_email(email):
          print("Invalid email")
          return


    while True:
        try:
           c.execute("INSERT INTO newusers (username, email, password) VALUES (?, ?, ?)",
                    (username, email, hashed)
                    )
           conn.commit()
           print("User registred successfully")
           break
        except:
           print("Username already exists")
         

#login function
def login_user():
    username = input("Enter your username: ")
    password = getpass.getpass("Enter your password: ")

    hashed = hash_password(password)
     
     #fetch data from database
    c.execute("SELECT * FROM newusers WHERE username = ?", (username,))
    user_row = c.fetchone() # retrieves the first row of the result set

    if not user_row:
        print("User not found")
        return
    
    #verify password by comparing hashed values
    if verify_password(password, user_row["password"]):
        print("Login successful")

        #generate jwt token
        token = my_token(username)
        print("Your token:", token)

    else:
        print("Invalid password")

#function to  reset password
def reset_password():
    username = input("Enter username: ")
    email = input("Enter email: ")

    #fetch and check if user  exists
    c.execute("SELECT * FROM newusers WHERE username = ? AND email = ?", (username, email))
    user = c.fetchone()
    if user:
        new_password = getpass.getpass("Enter new password: ")
        confirm_new_password = getpass.getpass("Confirm new password: ")

        if confirm_new_password != new_password:
            print("Invalid, password does not match")  
            return
        
        hashed = hash_password(new_password)

        c.execute("UPDATE newusers SET password = ? WHERE username = ? AND email = ?", (hashed, username, email))
        conn.commit()
        print("Password reset successfully...")
    else: 
        print("Invalid username or email❗")

    
#user menu
while True:
    print("\n === LOGIN SYSTEM MENU ===")
    print("1. Register")
    print("2. login")
    print("3.Forgot password")
    print("4 Exit")
    
    try:
      choice = input("Enter your choice:  ")
      if choice == "1":
         register_user()
      elif choice == "2":
         login_user()
      elif choice == "3":
         reset_password()
      elif choice == "4":
         break
      else:
         print("Invalid choice")
    except KeyboardInterrupt :
        print("\n[!] Program stopped by user. Saving progress")


# add OTP and verification 
# work on returns and if , functions : reset password
#add sqlite3
#add an email sender



    



