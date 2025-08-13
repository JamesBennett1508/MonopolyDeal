import json
import os
import gameFunctions as gf

def printDeck(deck: list[str]) -> None:
    for card in deck:
        print(f'{card}')

def runGame(game: gf.GameObject) -> None:
    won = False
    currentPlayer = game.players[game.turn]
    game.drawCards(currentPlayer, gf.DRAW_COUNT)
    while(not won):
        if currentPlayer.cards_played == 3:
            currentPlayer = game.incrementTurn()
        game.printBoard(hand = True)
        playerAction = getPlayerInput(currentPlayer)
        if playerAction == -1:
            currentPlayer = game.incrementTurn()
        else:
            cardPlayed = currentPlayer.hand[playerAction]
            match game.deck_values[cardPlayed]["type"]:
                case "property":
                    game.addProperty(currentPlayer, cardPlayed)
                    currentPlayer.hand.remove(cardPlayed)
                case "money":
                    currentPlayer.hand.remove(cardPlayed)
                    currentPlayer.money.append(cardPlayed)
                case "action":
                    actionSuccess = getActionInput(game, currentPlayer, cardPlayed)
                    if not actionSuccess: continue
                case "rent":
                    rentSuccess = getRentInput(game, currentPlayer, cardPlayed)
                    if not rentSuccess: continue
                case "structure":
                    structureSuccess = getStructureInput(game, currentPlayer, cardPlayed)
                    if not structureSuccess: continue
            currentPlayer.cards_played += 1

def getRentInput(game: gf.GameObject, player:gf.Player, card: str) -> bool:
    print("Would you like to play this rent card as money? Enter 1 for yes, 2 for cancel, or anything else for no:")
    response = input()
    try:
        response = int(response)
        if response == 1:
            return game.playMoney(player, card)
        elif response == 2:
            return False
    except ValueError: pass
    validColors = []
    for color in game.deck_values[card]["colors"]:
        if game.getRentValue(player, color) > 0:
            validColors.append(color)
    if not validColors:
        print("It looks like that rent card won't earn you any money...")
        input()
        return False
    else:
        print("For which color would you like to charge rent?")
        for index, color in enumerate(validColors):
            print(f"  ({index}) {color.upper()} - ${game.getRentValue(player, color)}M")
        response = None
        while(not response):
            response = input()
            try:
                response = int(response)
                if response >= 0 and response < len(validColors):
                    rentValue = game.getRentValue(player, validColors[response])
                    opponents = [p for p in game.players if p != player]
                    moneyList = []
                    propertyList = []
                    for opponent in opponents:
                        money, properties = getRentChargeInput(game, rentValue, opponent, player)
                        moneyList.append(money)
                        propertyList.append(properties)
                    game.rentCard(card, opponents, player, moneyList, propertyList)
                    return True
            except:
                pass




    #opponents = [p for p in game.players if p != player]
#Returns True if the card was played and the action succeeded
#Returns False otherwise (cancelled or failed)
def getActionInput(game: gf.GameObject, player: gf.Player, action: str) -> bool:
    print("Would you like to play this action as money? Enter 1 for yes, 2 for cancel, or anything else for no:")
    response = input()
    try:
        response = int(response)
        if response == 1:
            return game.playMoney(player, action)
        elif response == 2:
            return False
    except ValueError: pass
    opponents = [p for p in game.players if p != player]
    match action:
        case "PassGo":
            return game.PassGo(player)
        case "DebtCollector":
            print("Which player would you like to target? (Press Enter to cancel)")
            for index, opponent in enumerate(opponents):
                print(f" ({index}) {opponent.name}")
            target = None
            while(not target):
                target = input()
                if target == "":
                    return False
                try:
                    target = int(target)
                    if target < 0 or target >= len(opponents):
                        print(f"{target} is not a valid target. Enter a valid target, or press Enter to cancel")
                    else:
                        giver = opponents[target]
                        money, properties = getRentChargeInput(game, gf.DEBT_COLLECTOR_VALUE, giver, player)
                        game.debtCollector(giver, player, money, properties)
                        return True
                except:
                    print("Enter a valid target, or press Enter to cancel:")
        case "ItsMyBirthday":
            moneyList = []
            propertyList = []
            for opponent in opponents:
                money, properties = getRentChargeInput(game, gf.BIRTHDAY_VALUE, opponent, player)
                moneyList.append(money)
                propertyList.append(properties)
            game.ItsMyBirthday(opponents, player, moneyList, propertyList)
            return True
            
#returns Tuple (money, properties) for rent payment
def getRentChargeInput(game: gf.GameObject, value: int, giver: gf.Player, receiver: gf.Player) -> tuple[list[str], list[str]]:
    moneyList = []
    propertyList = []
    flattenedProperties = game.flattenSets(giver.sets)
    if game.getTotalValue(flattenedProperties, giver.money) <= value:
        return (giver.money, flattenedProperties)
    paymentOptions = flattenedProperties + giver.money
    paymentComplete = False
    while(not paymentComplete):
        totalValue = game.getTotalValue(propertyList, moneyList)
        game.printBoard()
        print(f"{giver.name} - it looks like you owe {receiver.name} ${value}M")
        print("Select the money and property you are giving:")
        for index, option in enumerate(paymentOptions):
            print(f" ({index}) {option} - ${game.deck_values[option]["value"]}M")
        if moneyList:
            print(f"Money selected: {", ".join(moneyList)}")
        if propertyList:
            print(f"Properties selected:")
            for property in propertyList:
                print(f"  {property} - ${game.deck_values[property]["value"]}M")
        print(f"Total value selected: ${totalValue}M")
        if totalValue >= value:
            response = None
            print("You have selected enough payment options. Enter 1 to confirm or 0 to redo")
            while(not response):
                response = input()
                try:
                    response = int(response)
                    if response == 1:
                        return (moneyList, propertyList)
                    if response == 0:
                        paymentOptions = flattenedProperties + giver.money
                        moneyList = []
                        propertyList = []
                        break
                except: pass
                print("That is not a valid response. Enter 1 to confirm or 0 to redo")
        else:
            response = input()
            try:
                response = int(response)
                if response >= 0 and response < len(paymentOptions):
                    option = paymentOptions.pop(response)
                    if "colors" in game.deck_values[option].keys():
                        propertyList.append(option)
                    else:
                        moneyList.append(option)
            except: pass

def getStructureInput(game: gf.GameObject, player: gf.Player, structure: str) -> bool:
    print("Would you like to play this structure as money? Enter 1 for yes, 2 for cancel, or anything else for no:")
    response = input()
    try:
        response = int(response)
        if response == 1:
            return game.playMoney(player, structure)
        elif response == 2:
            return False
    except ValueError: pass
    completedColors = []
    for set in player.sets:
        if not set:
            continue
        elif(game.isFullSet(set)): completedColors += set[0][0]
    if not completedColors:
        input("You don't have any completed properties to put this structure on...")
        return False
    elif game.deck_values[structure]["name"] == "House":
        response = None
        while(not response):
            print("You have the following valid property sets:")
            for index, color in enumerate(completedColors):
                print(f"  {index} {gf.colorString(color, [color])}")
            response = input("Enter the number for the set you want a property on:")
            try:
                response = int(response)
                if response >= 0 and response < len(completedColors):
                    game.addStructure(player, structure, completedColors[response])
                    return True
            except ValueError:
                pass
            response = None


#Returns the index of the card the player wants to play
#Returns -1 for passing turn
def getPlayerInput(player: gf.Player) -> int:
    response = None
    turnsLeft = gf.MAX_CARDS_PER_TURN - player.cards_played
    print(f"You have {turnsLeft} card{"s" if turnsLeft != 1 else ''} left this turn.")
    print("What card would you like to play? (Enter a number, or type 'pass' to pass turn):")
    while(response == None):
        response = input()
        try:
            if response.lower() == "pass":
                return -1
            response = int(response)
            if response < 0 or response >= len(player.hand):
                print("That card is not in your hand. Enter a different choice:")
                response = None
            else:
                return response
        except ValueError:
            response = None
            print("You entered an invalid input. Enter a different choice:")
        
def main():
    with open("cardData.json") as deck:
        sampleDeck = json.load(deck)
    game = gf.GameObject([gf.Player(f"Player {num + 1}") for num in range(2)], sampleDeck)
    game.dealCards()
    runGame(game)

if __name__ == "__main__":
    main()