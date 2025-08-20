import pygame
import random
import math

pygame.init()

#grids - 16*16

colourKey = (0,0,0)
backgroundColour = (167, 255, 100)

class Sprite(pygame.sprite.Sprite):
    def __init__(self,index, height, width,anim, x, y, adjacents):
        super().__init__()

        self.sheet = tilemap.list[index]
        for i in range(len(self.sheet)):
            self.sheet[i] = pygame.transform.scale(self.sheet[i],(height,width))
        self.height = height
        self.width = width
        self.spriteIndex = anim
        self.image =self.sheet[self.spriteIndex]
        self.image.set_colorkey(colourKey)

        rect = pygame.Rect((0,0,height,width))

        image = pygame.Surface(rect.size).convert()
        image.blit(self.image, rect)  

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.moving = "right"
        self.isLeft = False
        self.guardVisited = [[False for i in j]for j in floorPlan]
        self.guardCount = 0
        self.guardPath = [[x,y]]
        self.guardStep = [0,0]
        random.shuffle(adjacents)
        self.guardNodes = adjacents
    def updateSprite(self, anim):
        self.spriteIndex = anim
        self.image = self.sheet[self.spriteIndex]
        self.image.set_colorkey(colourKey)
        if self.isLeft == True:
            self.image = pygame.transform.flip(self.image,True,False)
            pass

class Tilemap:
    def __init__(self, tilePath, cutterPath):
        self.map = pygame.image.load(tilePath).convert()
        self.cuts = open(cutterPath,'r').read().splitlines()
        self.list = []

    def tilesToList(self, map, cuts, list, index):
        if index < len(cuts):
            i = cuts[index]
            i = i.split()
            if len(i) == 5:
                width, height = int(i[3]),int(i[4])
                x,y = int(i[1]), int(i[2])
                sub = map.subsurface(x,y,width,height)
                sub.set_colorkey(colourKey)
                list.append(sub)
            elif len(i) == 6:
                temp = []
                for j in range(int(i[5])):
                    width, height = int(i[3]),int(i[4])
                    x,y = int(i[1]) +width*j, int(i[2])
                    sub = map.subsurface(x,y,width,height)
                    temp.append(sub)    
                list.append(temp)
            self.tilesToList(map, cuts,list, index+1)

        else:
            self.list = list
            #return(list)


def BubbleSort(toSort, index):
    swapped = True
    while swapped:
        swapped = False
        for i in range(len(toSort)-1):
            if toSort[i][index] > toSort[i+1][index]:
                toSort[i], toSort[i+1] = toSort[i+1], toSort[i]
                swapped = True
            elif toSort[i][index] == toSort[i+1][index]:
                if toSort[i][index+2] > toSort[i+1][index+2]:
                    toSort[i], toSort[i+1] = toSort[i+1], toSort[i]
                    swapped = True

    return toSort
Width = 480
Height = 480
screen = pygame.display.set_mode((Width,Height))
pygame.display.set_caption("Museum Heist")

RED = (255, 0, 0)
WHITE = (255,255,255)
GREEN = (51, 163, 47)
BLACK = (0,0,0)
score = 0

pygame.mixer.music.load("heistMusic.mp3")
typingSound = pygame.mixer.Sound("typingSound.mp3")
typingSound2 = pygame.mixer.Sound("typingSound2.mp3")
typingSound3 = pygame.mixer.Sound("typingSound3.mp3")

Font1 = pygame.font.Font('freesansbold.ttf', 32)
Font2 = pygame.font.Font('freesansbold.ttf', 15)

endText = [Font1.render('GAME OVER', True, GREEN, BLACK),Font2.render("You stole " + str(score) + " paintings", True, GREEN, BLACK),Font2.render("Press space to retry...", True, GREEN, BLACK)]
endTextRect = [endText[0].get_rect(), endText[1].get_rect(),endText[2].get_rect()]
endTextRect[0].center, endTextRect[1].center, endTextRect[2].center = (Width // 2, Height // 4), (Width // 2, Height // 2.25), (Width // 2, Height // 1.75)


startTextStr = "Mission: ;;The British Museum has recently had a shipment ;of new priceless paintings. ;Your mission is to steal as many as you can, but ;watch out, they are heavily guarded by the finest ;security in britain. ;;Press space to begin..."
startText = Font2.render("", True, GREEN, BLACK)
startTextRect = startText.get_rect()

scoreText = Font2.render("Score: "+ str(score), True, GREEN, BLACK)
scoreTextRect = scoreText.get_rect()
scoreTextRect.center = (40, 15)

playing = True
clock = pygame.time.Clock()

tilemap = Tilemap("tileMap.png","cutout.txt")
paintings = Tilemap("Paintings.png", "paintingsCutOut.txt")
floorPlan = open("floorPlan.txt",'r').read().splitlines()
for i in range(len(floorPlan)):
    floorPlan[i] = floorPlan[i].split()

tilemap.tilesToList(tilemap.map,tilemap.cuts, tilemap.list,0)
paintings.tilesToList(paintings.map, paintings.cuts,paintings.list,0)
adjacents = [[0,-16],[16,0],[-16,0],[0,16]]
mySprite = Sprite(34,16,20,0, 32, 32, adjacents)


guards =[Sprite(36, 16, 28, 0, 400,400, adjacents),Sprite(36, 16, 28, 0, 256,256, adjacents),Sprite(36, 16, 28, 0, 352,352, adjacents), Sprite(36, 16, 28, 0, 176,176, adjacents)]
allSprites = pygame.sprite.Group()
allGuards = pygame.sprite.Group()
allSprites.add(mySprite)

for i in guards:
    allSprites.add(i)
    allGuards.add(i)

setTime = pygame.time.get_ticks()

walls = []
for i in range(len(floorPlan)):
        for j in range(len(floorPlan[i])):
            if floorPlan[i][j] == "x":
                walls.append(pygame.Rect(j*16,i*16,16,16))
def setPaintings():
    currentPaintings = []
    paintingRects = []
    for i in paintings.list:
        invalid = True
        while invalid:
            x = random.randrange(0,29)
            y = random.randrange(0,29)
            if floorPlan[y][x] != "x":
                invalid = False
        currentPaintings.append(pygame.transform.scale(i, (12, 12)))
        paintingRects.append(pygame.Rect((x*16, y*16, 16,16)))
    return currentPaintings, paintingRects
def startScreen(startText, startTextStr, startTextRect):
    temp = ""
    startTextRect.x = 50
    startTextRect.y = 60
    for i in startTextStr:
        if i == ";":
            temp = ""
            startTextRect.y += 30
            pygame.time.wait(200)
            continue
        elif i == ",":
            pygame.time.wait(100)
        temp += i
        startText = Font2.render(temp, True, GREEN, BLACK)
        pygame.mixer.Sound.play(random.choice([typingSound,typingSound2, typingSound3]))
        pygame.mixer.music.stop()
        pygame.time.wait(50)
        screen.blit(startText, startTextRect)
        pygame.display.flip()



    start = False
    while not start:
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return(False)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            pygame.mixer.music.play(-1)
            start = True
    

def gameOver(score, currentPaintings, paintingRects, guards):
    endText[1] = Font2.render("You stole " + str(score) + " paintings", True, GREEN, BLACK)
    currentPaintings, paintingRects = setPaintings()
    replay = False
    mySprite.rect.x,mySprite.rect.y = 32, 32
    allGuards.empty()
    allSprites.empty()
    allSprites.add(mySprite)
    adjacents = [[0,-16],[16,0],[-16,0],[0,16]]
    guards = []
    guards =[Sprite(36, 16, 28, 0, 400,400, adjacents),Sprite(36, 16, 28, 0, 256,256, adjacents),Sprite(36, 16, 28, 0, 352,352,adjacents), Sprite(36, 16, 28, 0, 176,176, adjacents)]
    for i in guards:
        allSprites.add(i)
        allGuards.add(i)
    screen.fill(BLACK)
    for i in range(len(endText)):
        screen.blit(endText[i], endTextRect[i])
    pygame.display.flip()

    while not replay:
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return (False, score, currentPaintings, paintingRects, guards)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            score = 0
            replay = True
    return (True, score, currentPaintings, paintingRects, guards)

currentPaintings, paintingRects = setPaintings()

startScreen(startText, startTextStr, startTextRect)

while playing:

    
    screen.fill((0,0,0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            playing = False
    #movement      
    keys = pygame.key.get_pressed()
    if keys[pygame.K_a] or keys[pygame.K_d] or keys[pygame.K_s] or keys[pygame.K_w]:
        #mySprite.moving = ""
        if keys[pygame.K_w]:
            mySprite.moving = "up"
            mySprite.rect.y -=1
        elif keys[pygame.K_s] :
            mySprite.moving = "down"
            mySprite.rect.y +=1
        elif keys[pygame.K_d] :
            mySprite.moving = "right"
            mySprite.isLeft = False
            mySprite.rect.x +=1

        elif keys[pygame.K_a]:
            mySprite.moving = "left"
            mySprite.isLeft = True
            mySprite.rect.x -=1

    elif "False" not in mySprite.moving: 
        mySprite.moving = mySprite.moving + "False"

    #if game won
    if len(currentPaintings) == 0:
        currentPaintings, paintingRects = setPaintings()
    collisions = mySprite.rect.collidelistall(walls)
   
    for i in collisions:   
        if "left" in mySprite.moving :
            mySprite.rect.x = walls[i].x+16
        elif "right" in mySprite.moving:
            mySprite.rect.x = walls[i].x -mySprite.width +4
        if  "up" in mySprite.moving and mySprite.rect.y + mySprite.height > walls[i].y + 3:
            mySprite.rect.y = walls[i].y+16
        elif "down" in mySprite.moving and mySprite.rect.y < walls[i].y:
            mySprite.rect.y = walls[i].y - mySprite.height -4
    
    if pygame.sprite.spritecollideany(mySprite, allGuards) != None:
        playing, score , currentPaintings, paintingRects, guards = gameOver(score, currentPaintings, paintingRects, guards)

    paintingCollisions = mySprite.rect.collidelistall(paintingRects)

    while len(paintingCollisions) > 0:
        currentPaintings.pop(paintingCollisions[len(paintingCollisions)-1])
        paintingRects.pop(paintingCollisions[len(paintingCollisions)-1])
        paintingCollisions.pop(len(paintingCollisions)-1)
        score += 1



    #Paint background/room
    for i in range(len(floorPlan)):
        for j in range(len(floorPlan[i])):
            if floorPlan[i][j] != "x":
                screen.blit(tilemap.list[int(floorPlan[i][j])], (j*16,i*16))
    for i in range(len(currentPaintings)):
        screen.blit(currentPaintings[i], paintingRects[i])
    #Animation
    toCheck = pygame.time.get_ticks()
    if toCheck - setTime >400:
        if "False" not in mySprite.moving:
            if mySprite.spriteIndex <3: mySprite.spriteIndex += 1
            else: mySprite.spriteIndex = 0
            mySprite.updateSprite(mySprite.spriteIndex)

        for guard in guards:
            if guard.spriteIndex < 3: guard.spriteIndex += 1
            else: guard.spriteIndex = 0
            guard.updateSprite(guard.spriteIndex)

        setTime = pygame.time.get_ticks()
    if "False" in mySprite.moving :
        mySprite.spriteIndex = 0
        mySprite.updateSprite(mySprite.spriteIndex)

    #Path Finder (Depth First search)
    for guard in guards:
        if abs(guard.guardStep[0]) != guard.guardStep[0] : guard.isLeft = True
        else: guard.isLeft = False
        if guard.rect.x % 16 != 0 or guard.rect.y % 16 !=0:
            guard.rect.x += guard.guardStep[0]
            guard.rect.y += guard.guardStep[1]
        else:
            if guard.guardCount >150:
                guard.guardCount = 0
                guard.guardPath = [[guard.rect.x,guard.rect.y]]
                guard.guardVisited = [[False for i in j]for j in floorPlan]
                random.shuffle(guard.guardNodes)

            for x,y in guard.guardNodes:
                if guard.rect.x + x >= 0 and guard.rect.x +x + 16 <= Width and guard.rect.y + y +48 <= Height and guard.rect.y + y >=0:
                    if floorPlan[(guard.rect.y + y + 16) //16][(guard.rect.x + x)// 16] != "x":
                        if guard.guardVisited[(guard.rect.y + y +16) //16][(guard.rect.x + x)// 16] == False:
                            guard.guardVisited[(guard.rect.y + y +16) //16][(guard.rect.x + x)// 16] = True
                            guard.guardPath.append([guard.rect.x,guard.rect.y])

                            guard.guardStep = [x/12,y/12]
                            guard.rect.x += guard.guardStep[0]
                            guard.rect.y += guard.guardStep[1]
                            guard.guardCount += 1
                            break
            else:
                if len(guard.guardPath) == 0:
                    guard.guardCount = 200
                else:
                    guard.guardStep = [guard.guardPath[len(guard.guardPath)-1][0]%16, guard.guardPath[len(guard.guardPath)-1][1]%16]
                    guard.rect.x += guard.guardStep[0]
                    guard.rect.y += guard.guardStep[1]
                    guard.guardPath = guard.guardPath[:-1]




    scoreText = Font2.render("Paintings: "+ str(score), True, GREEN, BLACK)
    screen.blit(scoreText, scoreTextRect)

    allSprites.update()
    allSprites.draw(screen)
    pygame.display.flip()
    clock.tick(40)


pygame.quit()