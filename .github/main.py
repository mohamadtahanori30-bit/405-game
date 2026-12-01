
import pygame,random,sys,math

pygame.init()

screen=pygame.display.set_mode((0,0),pygame.FULLSCREEN)
W,H=screen.get_size()
pygame.display.set_caption("Peugeot 405 Racing")
clock=pygame.time.Clock()

font=pygame.font.SysFont("arial",max(18,W//38),bold=True)
small=pygame.font.SysFont("arial",max(18,W//45),bold=True)
big=pygame.font.SysFont("arial",max(35,W//18),bold=True)

WHITE=(245,245,245)
BLACK=(12,12,12)
GRAY=(75,75,75)
RED=(205,25,25)
BLUE=(30,100,230)
GREEN=(20,180,70)
YELLOW=(240,210,30)

ROAD_LEFT=int(W*.19)
ROAD_RIGHT=int(W*.81)

player_x=W//2
player_y=int(H*.70)
speed=0
rpm=900
gear=1
score=0

game_over=False
engine_failed=False
engine_smoking=False
smoke_start=0
running=True

gas=False
brake=False
left=False
right=False
dragging=False

enemies=[]
smoke=[]
road_offset=0

button_size=int(min(W,H)*.18)

left_btn=pygame.Rect(20,H-button_size-20,button_size,button_size)
right_btn=pygame.Rect(35+button_size,H-button_size-20,button_size,button_size)
gas_btn=pygame.Rect(W-button_size-20,H-button_size*2-35,button_size,button_size)
brake_btn=pygame.Rect(W-button_size-20,H-button_size-20,button_size,button_size)

panel_w=int(button_size*2.1)
panel_h=int(button_size*1.35)
panel_x=W-panel_w-25
panel_y=H-button_size*2-panel_h-50
panel=pygame.Rect(panel_x,panel_y,panel_w,panel_h)

gears={
1:(panel_x+30,panel_y+35),
2:(panel_x+30,panel_y+panel_h-30),
3:(panel_x+panel_w//2,panel_y+35),
4:(panel_x+panel_w//2,panel_y+panel_h-30),
5:(panel_x+panel_w-30,panel_y+35),
-1:(panel_x+panel_w-30,panel_y+panel_h-30)
}

sx,sy=gears[1]

def text(t,x,y,color=WHITE,f=font):
    img=f.render(str(t),True,color)
    screen.blit(img,(int(x),int(y)))

def button(rect,label,color):
    pygame.draw.rect(screen,color,rect,border_radius=20)
    pygame.draw.rect(screen,WHITE,rect,4,border_radius=20)
    img=small.render(label,True,WHITE)
    screen.blit(img,img.get_rect(center=rect.center))

def draw_car(x,y,color):
    x=int(x)
    y=int(y)
    pygame.draw.rect(screen,color,(x-32,y,64,110),border_radius=12)
    pygame.draw.rect(screen,(90,150,180),(x-23,y+15,46,28),border_radius=6)
    pygame.draw.rect(screen,(65,110,140),(x-23,y+68,46,20),border_radius=5)
    pygame.draw.rect(screen,YELLOW,(x-27,y+4,12,7))
    pygame.draw.rect(screen,YELLOW,(x+15,y+4,12,7))
    for yy in (20,75):
        pygame.draw.rect(screen,BLACK,(x-39,y+yy,9,25))
        pygame.draw.rect(screen,BLACK,(x+30,y+yy,9,25))

def draw_road():
    global road_offset
    screen.fill((30,125,45))
    pygame.draw.rect(screen,(55,55,55),(ROAD_LEFT,0,ROAD_RIGHT-ROAD_LEFT,H))
    pygame.draw.rect(screen,WHITE,(ROAD_LEFT,0,6,H))
    pygame.draw.rect(screen,WHITE,(ROAD_RIGHT-6,0,6,H))
    road_offset=(road_offset+speed*.35)%100
    for y in range(-100,H,100):
        pygame.draw.rect(screen,WHITE,(W//2-5,int(y+road_offset),10,55))

def draw_shifter():
    pygame.draw.rect(screen,(25,25,25),panel,border_radius=12)
    pygame.draw.rect(screen,(170,170,170),panel,2,border_radius=12)
    xs=[panel_x+30,panel_x+panel_w//2,panel_x+panel_w-30]
    ys=[panel_y+35,panel_y+panel_h-30]
    for x in xs:
        pygame.draw.line(screen,GRAY,(x,ys[0]),(x,ys[1]),4)
    for y in ys:
        pygame.draw.line(screen,GRAY,(xs[0],y),(xs[2],y),4)
    for g,pos in gears.items():
        label="R" if g==-1 else str(g)
        color=YELLOW if gear==g else WHITE
        img=small.render(label,True,color)
        screen.blit(img,(pos[0]-6,pos[1]-25))
    pygame.draw.line(screen,WHITE,(sx,sy+7),(sx,sy+18),6)
    pygame.draw.circle(screen,(220,220,220),(int(sx),int(sy)),12)
    pygame.draw.circle(screen,BLACK,(int(sx),int(sy)),5)

def nearest_gear(x,y):
    closest=None
    distance=999999
    for g,pos in gears.items():
        d=math.hypot(x-pos[0],y-pos[1])
        if d<distance:
            distance=d
            closest=g
    if distance<45:
        return closest
    return None

def change_gear(new_gear):
    global gear,engine_smoking,smoke_start
    if new_gear==gear:
        return
    if gear==5 and new_gear==1 and not engine_failed:
        engine_smoking=True
        smoke_start=pygame.time.get_ticks()
        for i in range(35):
            smoke.append({
                "x":player_x+random.randint(-22,22),
                "y":player_y+100,
                "size":random.randint(8,17),
                "life":random.randint(45,85)
            })
    gear=new_gear

def spawn_enemy():
    lane=random.choice([
        ROAD_LEFT+80,
        ROAD_LEFT+160,
        W//2,
        ROAD_RIGHT-80
    ])
    enemies.append({
        "x":lane,
        "y":-130,
        "speed":random.uniform(2,5),
        "color":random.choice([BLUE,(230,230,230),(20,20,20),(180,30,30)])
    })

def update_car():
    global player_x,speed,rpm,score
    if engine_failed:
        speed=max(0,speed-.8)
        rpm=0
        return
    if gas:
        speed+=.12
    if brake:
        speed-=.22
    speed=max(0,min(speed,220))
    if gear==-1:
        if gas:
            speed=max(0,speed-.18)
    else:
        limits={1:55,2:90,3:130,4:175,5:220}
        speed=min(speed,limits[gear])
    if left:
        player_x-=5
    if right:
        player_x+=5
    player_x=max(ROAD_LEFT+45,min(ROAD_RIGHT-45,player_x))
    score+=speed/500
    if gear==-1:
        rpm=900+int(speed*25)
    else:
        rpm=900+int(speed*(1.5+gear*.45))
    rpm=min(rpm,7000)

def update_enemies():
    global game_over
    if engine_failed:
        return
    if random.randint(1,45)==1:
        spawn_enemy()
    for enemy in enemies[:]:
        enemy["y"]+=enemy["speed"]+speed*.035
        if enemy["y"]>H:
            enemies.remove(enemy)
            continue
        if abs(enemy["x"]-player_x)<55 and abs(enemy["y"]-player_y)<90:
            game_over=True

def update_smoke():
    global engine_smoking,engine_failed
    if engine_smoking and not engine_failed:
        if random.randint(1,3)==1:
            smoke.append({
                "x":player_x+random.randint(-25,25),
                "y":player_y+100,
                "size":random.randint(10,20),
                "life":random.randint(35,75)
            })
        if pygame.time.get_ticks()-smoke_start>2200:
            engine_smoking=False
            engine_failed=True
    for p in smoke[:]:
        p["y"]-=1.5
        p["x"]+=random.uniform(-.8,.8)
        p["size"]+=.12
        p["life"]-=1
        if p["life"]<=0:
            smoke.remove(p)

def draw_smoke():
    for p in smoke:
        size=int(p["size"])
        surf=pygame.Surface((size*2+4,size*2+4),pygame.SRCALPHA)
        pygame.draw.circle(surf,(25,25,25,150),(size+2,size+2),size)
        screen.blit(surf,(int(p["x"]-size),int(p["y"]-size)))

def draw_dashboard():
    pygame.draw.rect(screen,(20,20,20),(0,0,W,65))
    text("SPEED: "+str(int(speed))+" km/h",15,12)
    text("RPM: "+str(rpm),W*.30,12)
    text("GEAR: "+("R" if gear==-1 else str(gear)),W*.55,12)
    text("SCORE: "+str(int(score)),W*.76,12)
    pygame.draw.rect(screen,GRAY,(W*.30,42,180,9))
    pygame.draw.rect(screen,GREEN if rpm<5500 else RED,(W*.30,42,int(180*rpm/7000),9))

def draw_controls():
    button(left_btn,"LEFT",(40,75,170))
    button(right_btn,"RIGHT",(40,75,170))
    button(gas_btn,"GAS",(20,150,50))
    button(brake_btn,"BRAKE",(180,40,40))
    draw_shifter()

def reset_game():
    global player_x,speed,score,rpm,gear,game_over,enemies
    global sx,sy,smoke,engine_smoking,engine_failed
    global gas,brake,left,right,dragging
    player_x=W//2
    speed=0
    score=0
    rpm=900
    gear=1
    game_over=False
    enemies=[]
    smoke=[]
    engine_smoking=False
    engine_failed=False
    gas=brake=left=right=dragging=False
    sx,sy=gears[1]

def draw_game_over():
    overlay=pygame.Surface((W,H),pygame.SRCALPHA)
    overlay.fill((0,0,0,180))
    screen.blit(overlay,(0,0))
    if engine_failed:
        title="ENGINE FAILURE"
        subtitle="YATAQAN ZAD!"
    else:
        title="GAME OVER"
        subtitle="TRY AGAIN"
    img=big.render(title,True,RED)
    screen.blit(img,img.get_rect(center=(W//2,H//2-65)))
    text(subtitle,W//2-65,H//2-15,YELLOW)
    restart=pygame.Rect(W//2-110,H//2+45,220,65)
    button(restart,"RESTART",GREEN)
    return restart

while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False
        elif event.type==pygame.KEYDOWN:
            if event.key==pygame.K_ESCAPE:
                running=False
        elif event.type==pygame.MOUSEBUTTONDOWN:
            mx,my=event.pos
            if game_over or engine_failed:
                restart=pygame.Rect(W//2-110,H//2+45,220,65)
                if restart.collidepoint(mx,my):
                    reset_game()
                continue
            if left_btn.collidepoint(mx,my):
                left=True
            elif right_btn.collidepoint(mx,my):
                right=True
            elif gas_btn.collidepoint(mx,my):
                gas=True
            elif brake_btn.collidepoint(mx,my):
                brake=True
            elif panel.collidepoint(mx,my):
                dragging=True
                selected=nearest_gear(mx,my)
                if selected is not None:
                    change_gear(selected)
                    sx,sy=gears[gear]
        elif event.type==pygame.MOUSEMOTION:
            if dragging and not game_over and not engine_failed:
                mx,my=event.pos
                sx=max(panel_x+25,min(panel_x+panel_w-25,mx))
                sy=max(panel_y+25,min(panel_y+panel_h-20,my))
        elif event.type==pygame.MOUSEBUTTONUP:
            left=False
            right=False
            gas=False
            brake=False
            if dragging:
                selected=nearest_gear(sx,sy)
                if selected is not None:
                    change_gear(selected)
                sx,sy=gears[gear]
                dragging=False

    if not game_over:
        update_car()
        update_enemies()
        update_smoke()

    draw_road()
    for enemy in enemies:
        draw_car(enemy["x"],enemy["y"],enemy["color"])
    draw_car(player_x,player_y,BLACK)
    draw_smoke()
    draw_dashboard()
    draw_controls()

    if engine_smoking:
        text("ENGINE SMOKING!",W//2-100,85,RED,small)
    if engine_failed:
        text("ENGINE DAMAGED",W//2-110,85,RED,small)
    if game_over or engine_failed:
        draw_game_over()

    pygame.display.flip()

pygame.quit()
sys.exit()
