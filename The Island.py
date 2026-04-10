'''Connecting to db'''
import sqlite3
import time
import random
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'island.db')

def init_db():
    """Create tables and seed data on first run."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS Location (
            ID INTEGER PRIMARY KEY,
            Nimi TEXT NOT NULL,
            Tekstit TEXT NOT NULL,
            Extratekstit TEXT
        );
        CREATE TABLE IF NOT EXISTS Player (
            Player_ID INTEGER PRIMARY KEY,
            location_ID INTEGER NOT NULL REFERENCES Location(ID)
        );
        CREATE TABLE IF NOT EXISTS Items (
            Item_ID INTEGER PRIMARY KEY,
            Item_Name TEXT NOT NULL,
            Pickup_able INTEGER NOT NULL,
            Player_ID INTEGER REFERENCES Player(Player_ID),
            location_ID INTEGER NOT NULL REFERENCES Location(ID),
            examine TEXT
        );
        CREATE TABLE IF NOT EXISTS Siirtymä (
            Direction TEXT,
            From_ID INTEGER,
            To_ID INTEGER,
            Available INTEGER,
            PRIMARY KEY (From_ID, To_ID)
        );
    """)
    if cur.execute("SELECT COUNT(*) FROM Player").fetchone()[0] == 0:
        cur.executescript("""
            INSERT INTO Location VALUES
                (1,'Boat','You wake up in a motorboat. There is water surrounding you everywhere but north. There is also a note right next to you.',''),
                (2,'Docks','You walk on the dock, and look around. You see a boat south from you and road towards north.',''),
                (3,'Abandoned House','You just stepped inside something ravaged and miserable. I guess you can still call it a house. Seems like no one has bothered coming here in a long time. There''s a silver key laying on the floor.',''),
                (4,'Road4','You walk the footpath. Theres an abandoned house to your west, path to your north and path to your east.',''),
                (5,'Road5','You walk the footpath. Theres a path to your west, Town Hall in your north, footpath to your east and a dock to your south.',''),
                (6,'Road6','You walk the footpath. Theres a path to your west, path to your north and a bar to your east.',''),
                (7,'Bar','You enter the bar. It is dark and smoky, but still feels rather cozy. Another day you could sit down for couple of drinks. The place looks as abandoned as every other place in the Island, even all the gold has been left behind.',''),
                (8,'Road8','You walk the footpath. Theres a path to your south and a graveyard to your north.',''),
                (9,'Town Hall','You step inside the old office building. There is paper and other useless looking office equipment laying everywhere. You also spot a shovel in the corner. Why would anyone have a shovel in place like this?',''),
                (10,'Road10','You walk the footpath. Theres a path to your north and south.',''),
                (11,'Haunted house','You enter the haunted house. It is an old and creepy place with not much decoration. There are candles giving you vision. There is something in the corner. As you step closer, something creepy that seem to be floating in the air shows itself. You can see right through it!','You try to enter the haunted house, but a spooky ghost appears. The ghost demands your gold and shoos you away. You run for your life.'),
                (12,'Graveyard','You are at a graveyard. There are tombstones all around you and a rotten smell in the air. Looks like someone has buried something here... Something else than just bodies. You can see an old, dimly lit church standing ahead of you in the north. On your west you also spot something, but it is too dark to see. Theres also a pathway to your east.',''),
                (13,'Road13','You walk the pathway. Theres graveyard to your west and footpath to your east.',''),
                (14,'Road14','You walk the pathway. Theres path to your west and south. Theres also an old barn to your east.',''),
                (15,'Old Barn','You step inside the old barn, the building is barely standing at this point. There is hay laying everywhere, you see metal crowbar under a haystack.',''),
                (16,'Church','You are inside a church that seems to be a thousand years old. The walls have been painted from floor to ceiling and covered with huge religious mosaic art. There is gasoline on the floor at the altar. I wonder what was going on in here...',''),
                (17,'Victory','You win!','');

            INSERT INTO Player VALUES (1, 1);

            INSERT INTO Items VALUES
                (1,'Note',1,NULL,1,'The note is moist and sallow from the dampness. You try to read the note but most of the ink has become un-readable. You can make up few words though: Theres still some ... head for the barn! Watch out, theres a ... ... out of the island.'),
                (2,'Crowbar',1,NULL,15,'A heavy all access key!'),
                (3,'Gold',1,NULL,7,'Shiny!'),
                (4,'Town Hall key',1,NULL,11,'A town hall key. For being Ghost''s key, it looks rather boring.'),
                (5,'Shovel',1,NULL,9,'A tool for digging.'),
                (6,'House key',1,NULL,12,'A standard looking house key.'),
                (7,'Silver key',1,NULL,3,'A big silver key with a cross engraved in it.'),
                (8,'Gasoline',1,NULL,16,'A boat could use this.');

            INSERT INTO Siirtymä VALUES
                ('north',1,2,1),('north',2,5,1),('south',2,1,1),('south',5,2,1),
                ('west',5,4,1),('north',5,9,0),('east',5,6,1),('south',9,5,1),
                ('west',4,3,0),('north',4,8,1),('east',4,5,1),('east',3,4,1),
                ('south',8,4,1),('north',8,12,1),('south',12,8,1),('west',12,11,0),
                ('north',12,16,0),('east',12,13,1),('east',11,12,1),('south',16,12,1),
                ('west',13,12,1),('east',13,14,1),('west',14,13,1),('east',14,15,1),
                ('south',14,10,1),('west',15,14,1),('north',10,14,1),('south',10,6,1),
                ('north',6,10,1),('east',6,7,0),('west',6,5,1),('west',7,6,1),
                ('south',1,17,0);
        """)
    conn.commit()
    conn.close()

init_db()
db = sqlite3.connect(DB_PATH)

'''-------------------------------
ENGINE & movement
----------------------------------'''
def myprint(jono):
    rivin_pituus = 80
    lista = jono.split()
    käytetty = 0
    for sana in lista:
        if käytetty + len(sana) <= rivin_pituus:
            if käytetty>0:
                print(" ",end='')
                käytetty = käytetty + 1
            print (sana, end='')
        else:
            print ("")
            käytetty = 0
            print(sana, end='')
        käytetty = käytetty + len(sana)
    print ("")


#timesleep 0.3
def sleep03():
    time.sleep(0.3)
    return

#timesleep 0.1
def sleep01():
    time.sleep(0.1)
    return

#intro
def introfunc():
    print("-------------------------------------------------------------------")
    sleep03()
    print(" #######                  ###                                    ")
    sleep03()
    print("    #    #    # ######     #   ####  #        ##   #    # #####  ")
    sleep03()
    print("    #    #    # #          #  #      #       #  #  ##   # #    # ")
    sleep03()
    print("    #    ###### #####      #   ####  #      #    # # #  # #    # ")
    sleep03()
    print("    #    #    # #          #       # #      ###### #  # # #    # ")
    sleep03()
    print("    #    #    # #          #  #    # #      #    # #   ## #    # ")
    sleep03()
    print("    #    #    # ######    ###  ####  ###### #    # #    # #####  ")
    sleep03()
    print("-------------------------------------------------------------------")
    sleep03()
    myprint("Game designed by: Juho Huhtanen, Nina Räsänen and Tommi Volotinen at Metropolia, University of Applied Sciences.")
    time.sleep(5)
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()
    sleep01()
    print()

#victory
def victory():
    print("-------------------------------------------------------------------")
    sleep03()
    print("          _______             _______  _______  _______  _______  _______  _______  ______  ")
    sleep03()
    print("|\     /|(  ___  )|\     /|  (  ____ \(  ____ \(  ____ \(  ___  )(  ____ )(  ____ \(  __  \ ")
    sleep03()
    print("( \   / )| (   ) || )   ( |  | (    \/| (    \/| (    \/| (   ) || (    )|| (    \/| (  \  )")
    sleep03()
    print(" \ (_) / | |   | || |   | |  | (__    | (_____ | |      | (___) || (____)|| (__    | |   ) |")
    sleep03()
    print("  \   /  | |   | || |   | |  |  __)   (_____  )| |      |  ___  ||  _____)|  __)   | |   | |")
    sleep03()
    print("   ) (   | |   | || |   | |  | (            ) || |      | (   ) || (      | (      | |   ) |")
    sleep03()
    print("   | |   | (___) || (___) |  | (____/\/\____) || (____/\| )   ( || )      | (____/\| (__/  )")
    sleep03()
    print("   \_/   (_______)(_______)  (_______/\_______)(_______/|/     \||/       (_______/(______/ ")
    sleep03()
    print("-------------------------------------------------------------------")
    sleep03()
    myprint("Game designed by: Juho Huhtanen, Nina Räsänen and Tommi Volotinen at Metropolia, University of Applied Sciences.")
    input( "Press <Enter> to quit the game." )

#current place
def current():
    cur = db.cursor()
    cur.execute("SELECT location.Tekstit FROM location, player WHERE location.ID=player.location_ID")
    place = ([row[0] for row in cur.fetchall()])
    placestr = (str(place[0]))
    myprint(placestr)

#movement
def movement():
    cur = db.cursor()
    if userinput.lower() in ("north", "n", "go north", "go n"):
        value = cur.execute("SELECT siirtymä.To_ID FROM siirtymä INNER JOIN player ON siirtymä.From_ID = player.location_ID AND siirtymä.Direction = 'north';")
    elif userinput.lower() in ("south", "s", "go south", "go s"):
        value = cur.execute("SELECT siirtymä.To_ID FROM siirtymä INNER JOIN player ON siirtymä.From_ID = player.location_ID AND siirtymä.Direction = 'south';")
    elif userinput.lower() in ("west", "w", "go west", "go w"):
        value = cur.execute("SELECT siirtymä.To_ID FROM siirtymä INNER JOIN player ON siirtymä.From_ID = player.location_ID AND siirtymä.Direction = 'west';")
    elif userinput.lower() in ("east", "e", "go east", "go e"):
        value = cur.execute("SELECT siirtymä.To_ID FROM siirtymä INNER JOIN player ON siirtymä.From_ID = player.location_ID AND siirtymä.Direction = 'east';")
    value = [row[0] for row in cur.fetchall()]
    if value:
        valuestr = (str(value[0]))
        cur.execute("SELECT Available FROM siirtymä WHERE From_ID=? AND To_ID=?", (playerlocstr, valuestr))
        doorkey = [row[0] for row in cur.fetchall()]
        doorkeystr = (str(doorkey[0]))
        #print("doorketstr " + doorkeystr)
        #print("playerlocstr " + playerlocstr)
        if doorkeystr == '0':
            if playerlocstr == '6':
                print()
                myprint("The bar door won't budge, but it seems to be fairly loose. Maybe I could pry it open with some tools...")
                return
            elif playerlocstr == '5':
                print()
                myprint("The town hall's door looks sturdy. I'm going to need a key to open this one.")
                return
            elif playerlocstr == '4':
                print()
                myprint("The house looks really old and abandoned.. I wonder if there's a key around in this isle.")
                return
            elif playerlocstr == '12':
                if userinput.lower() in ("north", "n", "go north", "go n"):
                    print()
                    myprint("The church door is locked for good. There's got to be a key around...")
                    return
                else:
                    print()
                    haunted = cur.execute("SELECT Extratekstit FROM location WHERE ID = 11")
                    haunted = ([row[0] for row in cur.fetchall()])
                    hauntedstr = (str(haunted[0]))
                    print(hauntedstr)
                    return
        elif doorkeystr == '1':
            cur.execute("UPDATE player SET location_ID=?", (valuestr,))
            db.commit()
            print("\n" * 20)
            current()
            return
    else:
        print("I can't go that way!")
        return


'''----------------------------
ENGINE OVER. CONTENT AND COMMANDS BELOW
-------------------------------'''

#take
def take():
    cur = db.cursor()
    if userinput.lower() in ("pickup note", "pick-up note", "get note", "loot note", "take note", "take letter", "pickup letter", "take letter", "pick-up letter", "get letter", "loot letter"):
        value = cur.execute("SELECT `Player_ID` FROM `items` WHERE Item_Name='Note'")
        itemname = 'Note'
    elif userinput.lower() in ("pickup crowbar", "pick-up crowbar", "get crowbar", "loot crowbar", "take crowbar"):
        value = cur.execute("SELECT `Player_ID` FROM `items` WHERE Item_Name='Crowbar'")
        itemname = 'Crowbar'
    elif userinput.lower() in ("pickup gold", "pick-up gold", "get gold", "loot gold", "take gold", "pickup coins", "pick-up coins", "get coins", "loot coins", "take coins"):
        value = cur.execute("SELECT `Player_ID` FROM `items` WHERE Item_Name='Gold'")
        itemname = 'Gold'
    elif userinput.lower() in ("pickup town hall key", "pick-up town hall key", "get town hall key", "loot town hall key", "take town hall key", "pickup townhall key", "pick-up townhall key", "get townhall key", "loot townhall key", "take townhall key"):
        value = cur.execute("SELECT `Player_ID` FROM `items` WHERE Item_Name='Town Hall key'")
        itemname = 'Town Hall key'
    elif userinput.lower() in ("pickup shovel", "pick-up shovel", "get shovel", "loot shovel", "take shovel"):
        value = cur.execute("SELECT `Player_ID` FROM `items` WHERE Item_Name='Shovel'")
        itemname = 'Shovel'
    elif userinput.lower() in ("pickup house key", "pick-up house key", "get house key", "loot house key", "take house key"):
        value = cur.execute("SELECT `Player_ID` FROM `items` WHERE Item_Name='House key'")
        itemname = 'House key'
    elif userinput.lower() in ("pickup silver key", "pick-up silver key", "get silver key", "loot silver key", "take silver key"):
        value = cur.execute("SELECT `Player_ID` FROM `items` WHERE Item_Name='Silver key'")
        itemname = 'Silver key'
    elif userinput.lower() in ("pickup gasoline", "pick-up gasoline", "get gasoline", "loot gasoline", "take gasoline"):
        value = cur.execute("SELECT `Player_ID` FROM `items` WHERE Item_Name='Gasoline'")
        itemname = 'Gasoline'
    else:
        print()
        print("Command not recognized.")
        return
    value = [row[0] for row in cur.fetchall()]
    valuestr = (str(value[0]))
    itemloc = cur.execute("SELECT location_ID FROM items WHERE Item_Name=?", (itemname,))
    itemloc = [row[0] for row in cur.fetchall()]
    itemlocstr = (str(itemloc[0]))
    if valuestr == 'None':
        if playerlocstr == itemlocstr:
            cur.execute("UPDATE items SET Player_ID=1 WHERE Item_Name=?", (itemname,))
            db.commit()
            print()
            print("Picked up item: " + itemname.lower() + ".")
            if itemname == 'Gold':
                cur.execute("UPDATE siirtymä SET `Available`='1' WHERE  `From_ID`=12 AND `To_ID`=11;")
                db.commit()
                return
            if itemname == 'Note':
                cur.execute("UPDATE location SET `Tekstit`='You get on the motorboat. There is water surrounding you everywhere but north.' WHERE  `ID`=1;")
                db.commit()
                return
            if itemname == 'Crowbar':
                cur.execute("UPDATE location SET `Tekstit`='You step inside the old barn, the building is barely standing at this point...' WHERE  `ID`=15;")
                db.commit()
                return
            if itemname == 'Shovel':
                cur.execute("UPDATE location SET `Tekstit`='You step inside the old office building. There's paper and other useless looking office equipment laying everywhere...' WHERE  `ID`=9;")
                db.commit()
                return
            if itemname == 'Silver key':
                cur.execute("UPDATE location SET `Tekstit`='You just stepped inside something ravaged and miserable. I guess you can still call it a house.' WHERE  `ID`=3;")
                db.commit()
                return
            if itemname == 'Gasoline':
                cur.execute("UPDATE location SET `Tekstit`='You are inside a church that seems to be a thousand years old. The walls have been painted from floor to ceiling and covered with huge religious mosaic art.' WHERE  `ID`=16;")
                db.commit()
                return
            else:
                return
        else:
            print()
            print("No such item located here.")
            return
    else:
        print()
        print("I already have that item.")
        return

#examine
def examine():
    cur = db.cursor()
    if userinput.lower() in ("examine note", "inspect note", "check note", "read note", "use note"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Note'")
        itemname = 'Note'
    elif userinput.lower() in ("examine crowbar", "inspect crowbar", "check crowbar"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Crowbar'")
        itemname = 'Crowbar'
    elif userinput.lower() in ("examine gold", "inspect gold", "check gold"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Gold'")
        itemname = 'Gold'
    elif userinput.lower() in ("examine town hall key", "inspect town hall key", "check town hall key", "examine townhall key", "inspect townhall key", "check townhall key"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Town hall Key'")
        itemname = 'Town hall key'
    elif userinput.lower() in ("examine shovel", "inspect shovel", "check shovel"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Shovel'")
        itemname = 'Shovel'
    elif userinput.lower() in ("examine house key", "inspect house key", "check house key"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='House Key'")
        itemname = 'House Key'
    elif userinput.lower() in ("examine silver key", "inspect silver key", "check silver key"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Silver Key'")
        itemname = 'Silver Key'
    elif userinput.lower() in ("examine gasoline", "inspect gasoline", "check gasoline"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Gasoline'")
        itemname = 'Gasoline'
    else:
        print()
        print("Command not recognized.")
        return
    value = [row[0] for row in cur.fetchall()]
    valuestr = (str(value[0]))
    if valuestr == 'None':
        print()
        print("You do not have that item.")
        return
    else:
        print()
        cur.execute("SELECT examine FROM items WHERE Item_Name=?", (itemname,))
        sql = ([row[0] for row in cur.fetchall()])
        sqlstr = (str(sql[0]))
        myprint(sqlstr)
        return

#useitem
def use():
    cur = db.cursor()
    if userinput.lower() in ("use crowbar", "unlock bar door", "open baar door"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Crowbar'")
        itemname = 'Crowbar'
    elif userinput.lower() in ("use town hall key", "use town hallkey", "use townhall key", "use townhallkey", "unlock townhall", "unlock town hall"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Town Hall key'")
        itemname = 'Town Hall key'
    elif userinput.lower() in ("use shovel", "dig shovel", "dig with shovel", "dig spade", "dig with spade", "dig ground"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Shovel'")
        itemname = 'Shovel'
    elif userinput.lower() in ("use house key", "use housekey", "unlock house", "unlock abandonedhouse", "unlock abandoned house"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='House key'")
        itemname = 'House key'
    elif userinput.lower() in ("use silver key", "use silverkey", "unlock church"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Silver key'")
        itemname = 'Silver key'
    elif userinput.lower() in ("use gasoline", "pour gasoline", "use gas", "tank boat", "tank tanker", "tank the tanker"):
        value = cur.execute("SELECT Player_ID FROM items WHERE Item_Name='Gasoline'")
        itemname = 'Gasoline'
    elif userinput.lower() in ("use key", "use key on door"):
        print()
        print("You have to be more specific of which key to use!")
        return
    else:
        print()
        print("Command not recognized.")
        return
    value = [row[0] for row in cur.fetchall()]
    valuestr = (str(value[0]))
    if valuestr == 'None':
        print()
        print("You do not have that item.")
        return
    else:
        if itemname == 'Crowbar':
            if playerlocstr == '6':
                cur.execute("UPDATE siirtymä SET `Available`='1' WHERE  `From_ID`=6 AND `To_ID`=7;")
                db.commit()
                print()
                print("You unlock the bar door with your crowbar.")
                return
            else:
                print()
                print("I can't use that here!")
                return
        elif itemname == 'Town Hall key':
            if playerlocstr == '5':
                cur.execute("UPDATE siirtymä SET `Available`='1' WHERE  `From_ID`=5 AND `To_ID`=9;")
                db.commit()
                print()
                print("You unlock the town hall with the key.")
                return
            else:
                print()
                print("I can't use that here!")
                return
        if itemname == 'Shovel':
            if playerlocstr == '12':
                cur.execute("UPDATE items SET `Player_ID`='1' WHERE  `Item_ID`=6;")
                db.commit()
                print()
                print("You dig the ground and find a 'House key'.")
                return
            else:
                print()
                print("I can't use that here!")
                return
        elif itemname == 'House key':
            if playerlocstr == '4':
                cur.execute("UPDATE siirtymä SET `Available`='1' WHERE  `From_ID`=4 AND `To_ID`=3;")
                db.commit()
                print()
                print("You unlock the house with your key.")
                return
            else:
                print()
                print("I can't use that here!")
                return
        elif itemname == 'Silver key':
            if playerlocstr == '12':
                cur.execute("UPDATE siirtymä SET `Available`='1' WHERE  `From_ID`=12 AND `To_ID`=16;")
                db.commit()
                print()
                print("You unlock the church with your Silver key.")
                return
            else:
                print()
                print("I can't use that here!")
                return
        elif itemname == 'Gasoline':
            if playerlocstr == '1':
                cur.execute("UPDATE siirtymä SET `Available`='1' WHERE  `From_ID`=1 AND `To_ID`=17;")
                db.commit()
                print()
                print("You pour the gasoline into the tank.")
                return
            else:
                print()
                print("I can't use that here!")
                return

#check inventory
def inventory():
    cur = db.cursor()
    items = cur.execute("SELECT Item_Name FROM items WHERE Player_ID=1")
    items = cur.fetchall()
    if items:
        print()
        print("You have the following items:")
        for row in items:
            print(row[0], end=" ")
        print()
        return
    else:
        print()
        print("No items in inventory.")
        return

#drive boat to home
def boat():
    cur = db.cursor()
    if playerlocstr == '1':
        available = cur.execute("SELECT Available FROM siirtymä WHERE From_ID=1 AND To_ID=17")
        available = [row[0] for row in cur.fetchall()]
        availablestr = (str(available[0]))
        if availablestr == '1':
            cur.execute("UPDATE player SET `location_ID`='17' WHERE  `Player_ID`=1;")
            db.commit()
            print()
            print("You start the boat and drive far far away, until you find civilization and safety.")
            return
        else:
            print()
            print("The boat doesn't have any gas in it!")
            return
    else:
        print()
        print("I'm not in the boat...")
        return

#help
def commands():
    print()
    print("Moving in the world: north, east, south, west.")
    print("Other commands: Use, examine, pickup, inventory, read.")
    return


'''----------------------------------------
MINIGAME STARTS HERE
----------------------------------------'''
def round():
    cur = db.cursor()
    input( "Press <Enter> to roll dice" )
    g_roll = random.randint(1, 6)
    p_roll = random.randint(1, 6)

    print()
    print("Ghost's roll is " + str(g_roll) + " and your roll is " + str(p_roll))

    if p_roll > g_roll:
        print("You win. You get the key.")
        sleep03()
        print()
        myprint("The ghost goes insane from you winning. He proceeds to give you the key, and tells you to never return. The key looks to be suitable for the town hall.")
        sleep03()
        print()
        myprint("You find yourself at the graveyard. There's path to your south and west. Theres also church to your north and a haunted house to your west.")
        cur.execute("UPDATE items SET `Player_ID`='1' WHERE  `Item_ID`=4;")
        cur.execute("UPDATE player SET `location_ID`='12' WHERE  `Player_ID`=1;")
        cur.execute("UPDATE siirtymä SET `Available`='0' WHERE  `From_ID`=12 AND `To_ID`=11;")
        cur.execute("UPDATE location SET `Extratekstit`='The ghost instantly rushes to you once you open the door and is threathening you.. Maybe it would be the best if I returned to the graveyard...' WHERE  `ID`=11;")
        db.commit()
        return

    elif p_roll == g_roll:
        print()
        print("Draw. Try again!")
        return "Draw"
    else:
        print()
        print("Ghost wins. You lost your gold.")
        cur.execute("UPDATE items SET `Player_ID`= NULL WHERE  `Item_ID`=3;")
        cur.execute("UPDATE siirtymä SET `Available`='0' WHERE  `From_ID`=12 AND `To_ID`=11;")
        myprint("You find yourself at the graveyard. There's path to your south and west. Theres also church to your north and a haunted house to your west.")
        cur.execute("UPDATE player SET `location_ID`='12' WHERE  `Player_ID`=1;")
        db.commit()
        return "Ghost"

def game():
    game_running = True
    while game_running:
        round_winner = round()
        if round_winner!="Draw":
            game_running = False

def ghost_encounter():
    cur = db.cursor()
    cur.execute("SELECT Player_ID FROM items WHERE Item_ID=4")
    value = [row[0] for row in cur.fetchall()]
    valuestr = (str(value[0]))
    if valuestr != 1:
        print()
        myprint("I'm willing to give you this key, if you are willing to risk all of your gold. We will both roll the dice. The one with the bigger number wins.")
        command = input("Do you want to play? ")
        if command in [ "roll", "yes", "ok" ]:
            game()
        else:
            print()
            myprint("Go away then... The ghost shoo's you away, you run for your life!")
            myprint("You find yourself at the graveyard. There's path to your south and west. Theres also church to your north and a haunted house to your west.")
            cur.execute("UPDATE player SET `location_ID`='12' WHERE  `Player_ID`=1;")
            db.commit()
            return
    else:
        return

'''----------------------------------------'''

#INTRO
playerloc = 1
print("\n"*20)
introfunc()
print("\n"*20)
current()
cur = db.cursor()
cur.execute("UPDATE location SET `Tekstit`='You get on the motorboat. There is water surrounding you everywhere but north. There is also a note on the boat.' WHERE  `ID`=1;")
db.commit()
playerlocstr = 1

#Main
while playerlocstr != '17':
    cur = db.cursor()
    cur.execute("SELECT location_ID FROM Player")
    playerloc = [row[0] for row in cur.fetchall()]
    playerlocstr = (str(playerloc[0]))
    if playerlocstr == '11':
        ghost_encounter()
    else:
        sleep03()
        userinput = input("Give a command: ")

        #movement
        if userinput.lower() in ("north", "n", "go north", "go n", "south", "s", "go south", "go s", "west", "w", "go west", "go w", "east", "e", "go east", "go e"):
            movement()

        #1 word, not specific enough phrases
        elif userinput.lower() in ("pickup", "pick-up", "get", "loot", "take", "read", "examine", "inspect"):
            print()
            print("You have to be more specific!")

        #take
        elif userinput.lower() in ("pickup note", "pick-up note", "get note", "loot note", "take note", "take letter", "pickup letter", "take letter", "pick-up letter",
                                   "get letter", "loot letter", "pickup crowbar", "pick-up crowbar", "get crowbar", "loot crowbar", "take crowbar", "pickup gold", "pick-up gold",
                                   "get gold", "loot gold", "take gold", "pickup coins", "pick-up coins", "get coins", "loot coins", "take coins", "pickup town hall key", "pick-up town hall key",
                                   "get town hall key", "loot town hall key", "take town hall key", "pickup townhall key", "pick-up townhall key", "get townhall key", "loot townhall key",
                                   "take townhall key", "pickup shovel", "pick-up shovel", "get shovel", "loot shovel", "take shovel", "pickup house key", "pick-up house key", "get house key",
                                   "loot house key", "take house key", "pickup silver key", "pick-up silver key", "get silver key", "loot silver key", "take silver key", "pickup gasoline",
                                   "pick-up gasoline", "get gasoline", "loot gasoline", "take gasoline"):
            take()

        # examine/read/inspect
        elif userinput.lower() in ("read letter", "examine letter", "inspect letter", "read note", "inspect note", "check note", "read note", "examine note",
                                    "examine crowbar", "inspect crowbar", "check crowbar", "examine gold", "inspect gold", "check gold",
                                    "examine town hall key", "inspect town hall key", "check town hall key", "examine townhall key",
                                    "inspect townhall key", "check townhall key", "examine shovel", "inspect shovel", "check shovel",
                                    "examine house key", "inspect house key", "check house key", "examine silver key", "inspect silver key",
                                    "check silver key", "examine gasoline", "inspect gasoline", "check gasoline", "use note"):
            examine()

        #use item on something
        elif userinput.lower() in ("use crowbar", "use town hall key", "use town hallkey", "use shovel", "dig shovel", "use house key", "use housekey",
                                   "use silver key", "use silverkey", "use gasoline", "pour gasoline", "use townhall key", "use townhallkey",
                                   "unlock bar door", "open baar door", "unlock townhall", "unlock town hall", "dig with shovel",
                                   "dig spade", "dig with spade", "dig ground", "unlock house", "unlock abandonedhouse", "unlock abandoned house", "unlock church",
                                   "use gas", "tank boat", "tank tanker", "tank the tanker"):
            use()

        #checks inventory
        elif userinput.lower() in ("inventory", "i", "bag", "bags", "keys", "items"):
            inventory()

        #using boat/driving boat
        elif userinput.lower() in ("use boat", "drive boat", "launch boat", "start boat", "use motorboat", "drive motorboat", "launch motorboat", "start motorboat"):
            boat()
            cur.execute("SELECT location_ID FROM Player")
            playerloc = [row[0] for row in cur.fetchall()]
            playerlocstr = (str(playerloc[0]))
            if playerlocstr == '17':
                print()
                victory()

        #help
        elif userinput.lower() in ("help", "commands"):
            commands()

        #if command is not supported
        else:
            print()
            print("Command not recognized.")