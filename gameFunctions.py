import random
import json
import os

DRAW_COUNT = 2
MAX_CARDS_PER_TURN = 3
MAX_SETS = 12
DEBT_COLLECTOR_VALUE = 5
BIRTHDAY_VALUE = 2

CONSOLE_COLORS = {
    "dark_blue": "\033[0;34m",     
    "brown": "\033[0;33m",         
    "light_blue": "\033[1;34m",    
    "pink": "\033[1;35m",          
    "orange": "\033[0;31m",       
    "red": "\033[1;31m",           
    "yellow": "\033[1;33m",        
    "green": "\033[0;32m",         
    "railroad": "\033[1;37m",      
    "utility": "\033[0;36m"        
}
os.system('color')   

def colorString(source: str, colors: list[str]) -> str:
    reset = "\033[0m"
    if(len(colors) == 1):
        return CONSOLE_COLORS[colors[0]] + source + reset
    colorCount = 0
    colorIndex = 0
    newString = CONSOLE_COLORS[colors[0]]
    for letter in source:
        newString += letter
        colorCount += 1
        if(colorCount > len(source) / len(colors)):
            colorCount = 0
            colorIndex = (colorIndex + 1) % len(colors)
            newString += CONSOLE_COLORS[colors[colorIndex]]
    return newString + reset

with open("set_values.json") as setValues:
    SET_VALUES = json.load(setValues)

class Player:
    def __init__(self, name: str, hand: list[str] = None, money: list[str] = None, sets: list[list[str]] = None, cards_played = 0):
        self.hand = hand or []
        self.money = money or []
        self.sets = sets or [[] for _ in range(MAX_SETS)]
        self.cards_played = cards_played
        self.name = name

class GameObject:
    def __init__(self, players: list[Player], deck_values: dict, discard: list[str] = None):
        self.players = players
        self.deck_values = deck_values
        self.deck = []
        for key in deck_values:
            for _ in range(deck_values[key]["count"]):
                self.deck.append(key)
        self.shuffleDeck()
        self.discard = discard or []
        self.turn = 0 #First player in the list goes first

    def addProperty(self, player: Player, card: str) -> None:
        deckDict = self.deck_values
        for set in player.sets:
            if not set:
                set.append(card)
                return
            for property in set:
                if deckDict[property]["type"] == "property" and deckDict[card]["colors"][0] in deckDict[property]["colors"] :
                    set.append(card)
                    return
    
    def removeProperty(self, player: Player, property: str) -> None:
        for set in player.sets:
            if property in set:
                set.remove(property)
                return           
    def CheckJustSayNo(self, user:Player) -> bool:
        if "JustSayNo" in user.hand: return True
        return False
    
    def DealBreaker(self, user: Player) -> bool:
        pass
    
    def ForcedDeal(self, user:Player) -> bool:
        pass

    def SlyDeal(self, user:Player) -> bool:
        pass
    
    def PassGo(self, user:Player) -> bool:
        if "PassGo" not in user.hand: return False
        user.hand.remove("PassGo")
        for _ in range(2):
            user.hand.append(self.deck.pop())
        return True
   
    #INCLUDE CHECKS FOR HOUSES AND HOTELS
    def getRentValue(self, player: Player, color:str) -> int:
        totalColor = 0
        structureValue = 0
        for set in player.sets:
            colorCount = 0
            for card in set:
                if self.deck_values[card]["type"] == "structure":
                    structureValue += self.deck_values[card]["value"]
                if color in self.deck_values[card]["colors"]:
                    colorCount += 1
                else: break
            totalColor = max(colorCount, totalColor)
        if totalColor == 0:
            return 0
        elif totalColor >= SET_VALUES[color]["full_set"]:
            return SET_VALUES[color]["rent"][-1] + structureValue
        else:
            return SET_VALUES[color]["rent"][totalColor - 1]
        
    def handToDiscard(self, player: Player, card: str) -> None:
        player.hand.remove(card)
        self.discard.append((card, player.name))

    def shuffleDeck(self):
        random.shuffle(self.deck)
    
    def printPlayerCards(self, player: Player, colors: bool = False):
        print(f"\n{player.name}'s Hand:")
        for index, card in enumerate(player.hand):
                cardType = self.deck_values[card]["type"]
                if not colors:
                    print(f'({index}) {card}')
                elif cardType == "property":
                    print(f"({index}){colorString(card, self.deck_values[card]["colors"])}")
                else:
                    print(f'({index}){card}')
        print()

    def printPlayerProperties(self, player: Player):
        totalPropertyValue = self.getTotalValue(properties=self.flattenSets(player.sets))
        print(f"{player.name}'s Properties:")
        for set in player.sets:
            if not set:
                continue
            color = self.deck_values[set[0]]["colors"][0]
            print(f"{colorString(color.upper(), [color])}")
            for card in set:
                print(f"  {colorString(card, self.deck_values[card]["colors"])} - ${self.deck_values[card]["value"]}M")
        print(f"Property Value: ${totalPropertyValue}M")
 
    def printPlayerMoney(self, player: Player):
        totalMoney = self.getTotalValue(money = player.money)
        print(f"{player.name}'s Money:")
        for card in player.money:
            value = self.deck_values[card]["value"]
            if self.deck_values[card]["type"] == "money":
                print(f"  {card}")
            else:
                print(f"  {card}: ${value}M")
        print(f"Money Value: ${totalMoney}M")

    def printBoard(self, hand: bool = False):
        dividerLen = 30
        os.system('cls')
        print(f"{"-" * dividerLen}")
        for player in self.players:
            self.printPlayerProperties(player)
            self.printPlayerMoney(player)
            print(f"{"-" * dividerLen}")
        if hand:
            self.printPlayerCards(self.players[self.turn], colors = True)
            print(f"It's {self.players[self.turn].name}'s Turn:")
    
    def drawCards(self, player: Player, count: int):
        for _ in range(count):
            if not self.deck:
                while self.discard:
                    self.deck.append(self.discard.pop())
                self.shuffleDeck()
            player.hand.append(self.deck.pop())

    def dealCards(self, count: int = 7):
        for player in self.players:
            self.drawCards(player, count)
    
    def incrementTurn(self) -> None:
        self.players[self.turn].cards_played = 0
        self.turn = (self.turn + 1) % len(self.players)
        nextPlayer = self.players[self.turn]
        self.drawCards(nextPlayer, DRAW_COUNT)
        return nextPlayer
    
    #Note: Run checkPaymentValidity to ensure collectRent works
    def collectRent(self, receiver: Player, giver: Player, 
                    money: list[str] = None, properties: list[str] = None) -> bool:
        if money:
            for card in money:
                giver.money.remove(card)
                receiver.money.append(card)
        if properties:  
            for property in properties:
                self.removeProperty(giver, property)
                self.addProperty(receiver, property)

    def checkPaymentValidity(self, player: Player, 
                    money: list[str] = None, properties: list[str] = None) -> bool:
        playerProperties = self.flattenSets(player.sets)
        if money:
            for card in money:
                if card not in player.money:
                    return False
            for property in properties:
                if property not in playerProperties:
                    return False

    def getTotalValue(self, properties: list[str] = None, money: list[str] = None):
        totalValue = 0
        if properties:
            for property in properties: totalValue += self.deck_values[property]["value"]
        if money:
            for card in money: totalValue += self.deck_values[card]["value"]
        return totalValue

    def flattenSets(self, sets: list[list[str]]):
        return [property for set in sets for property in set]
    
    def debtCollector(self, target: Player, user: Player, 
                    money: list[str] = None, properties: list[str] = None) -> bool:
        if "DebtCollector" not in user.hand:
            return False
        else:
            self.collectRent(user, target, money, properties)
            self.handToDiscard(user, "DebtCollector")
            return True
        
    #Receives a list of players with matching indexes to lists of tuples (money, properties) as payments
    def ItsMyBirthday(self, targets: list[Player], user: Player, 
                      money: list[list[str]], properties: list[list[str]]):
        if "ItsMyBirthday" not in user.hand:
            return False
        for index, target in enumerate(targets):
            self.collectRent(user, target, money[index], properties[index])
        self.handToDiscard(user,"ItsMyBirthday")
        return True
    
    def rentCard(self, card: str, targets: list[Player], user: Player, 
                      money: list[list[str]], properties: list[list[str]]):
        if card not in user.hand:
            return False
        for index, target in enumerate(targets):
            self.collectRent(user, target, money[index], properties[index])
        self.handToDiscard(user, card)
        return True

    def playMoney(self, user:Player, userCard:str) -> bool:
        if userCard not in user.hand: return False
        user.hand.remove(userCard)
        user.money.append(userCard)
        return True
    
    def isFullSet(self, set: list[str]) -> bool:
        if len(set) == 0:
            return False
        color = self.deck_values[set[0]]["colors"][0]
        count = 0
        for card in set:
            #Skipping Houses/Hotels
            if self.deck_values[card]["type"] == "structure":
                continue
            else: count += 1
        if count >= SET_VALUES[color]["full_set"]:
            return True
        else: return False

    def addStructure(self, player: Player, structure: str, color: str):
        for set in player.sets:
            if set[0][0] == color:
                set.append(structure)
                return
    
