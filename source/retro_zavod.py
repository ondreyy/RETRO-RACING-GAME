import pygame, sys, random, time, os

# --- INICIALIZACE ---
pygame.init()
pygame.mixer.init()

# --- NASTAVENÍ OKNA ---
sirka_okna, vyska_okna = 800, 600
is_fullscreen = False
okno = pygame.display.set_mode((sirka_okna, vyska_okna), pygame.SCALED)
pygame.display.set_caption("RƎTRO RACING")
hodiny = pygame.time.Clock()

# --- ZVUKY ---
try:
    pygame.mixer.music.load("soundtrack.mp3")
    pygame.mixer.music.set_volume(0.3)
    # Načtení zvuku bouračky
    crash_sound = pygame.mixer.Sound("crashzvuk.mp3") 
except Exception as e:
    print(f"Chyba při načítání zvuků: {e}")
    crash_sound = None

# --- FONT ---
try:
    vcr_font_cesta = "VCR_OSD_MONO.ttf"
    font_velky = pygame.font.Font(vcr_font_cesta, 32)
    font_options_label = pygame.font.Font(vcr_font_cesta, 28)
    font_options_toggle = pygame.font.Font(vcr_font_cesta, 32)
except:
    font_velky = pygame.font.SysFont("Arial", 32, bold=True)
    font_options_label = pygame.font.SysFont("Arial", 28, bold=True)
    font_options_toggle = pygame.font.SysFont("Arial", 32, bold=True)

# --- LOGIKA REKORDŮ ---
def spravuj_highscore(skore=None):
    soubor = "best_score.txt"
    if skore is None:
        if not os.path.exists(soubor): return 0
        with open(soubor, "r") as f:
            try: return int(f.read().strip())
            except: return 0
    else:
        aktualni_best = spravuj_highscore()
        if skore > aktualni_best:
            with open(soubor, "w") as f: f.write(str(skore))

def reset_highscore():
    if os.path.exists("best_score.txt"): os.remove("best_score.txt")

# --- NAČTENÍ GRAFIKY ---
def nacti(cesta, size=None):
    try:
        img = pygame.image.load(cesta).convert_alpha()
        if size: img = pygame.transform.scale(img, size)
        return img
    except:
        s = pygame.Surface(size if size else (50, 50)); s.fill((255, 0, 255))
        return s

sirka_a, vyska_a = 75, 112
fotoauta = nacti("obrazky/auto8.png", (sirka_a, vyska_a))
f2, f3, f4, f5, f6 = [nacti(f"obrazky/auto{i}.png", (sirka_a, vyska_a)) for i in range(2, 7)]
f2_proto, f3_proto, f6_proto = [pygame.transform.flip(x, False, True) for x in [f2, f3, f6]]

menufoto = nacti("menu/RetroRacingMENU.png", (800, 600))
optionsfoto = nacti("menu/OptionsMenu.png", (800, 600))
pausefoto = nacti("menu/PauseMenu.png", (800, 600))
silnice = nacti("obrazky/silnicepre.png", (600, 600))
trava1 = nacti("obrazky/trava.png", (100, 600))
trava2 = pygame.transform.flip(trava1, True, False)

play_b, play_b2 = nacti("menu/playbutton.png"), nacti("menu/playbutton2.png")
opt_b, opt_b2 = nacti("menu/optionsbutton.png"), nacti("menu/optionsbutton2.png")
quit_b, quit_b2 = nacti("menu/quitbutton.png"), nacti("menu/quitbutton2.png")
back_b, back_b2 = nacti("menu/back_button.png"), nacti("menu/back_button2.png")
cont_b, cont_b2 = nacti("menu/continue.png"), nacti("menu/continue2.png")
rest_b, rest_b2 = nacti("menu/restart.png"), nacti("menu/restart2.png")
pausetext, pausetext2 = nacti("obrazky/Pause.png", (62, 57)), nacti("obrazky/Pause2.png", (62, 57))
crashfoto = nacti("obrazky/crashed.png")
crashexploze = nacti("obrazky/crash.png", (150, 150))

# --- POMOCNÉ FUNKCE ---
def toggle_fullscreen():
    global is_fullscreen, okno
    is_fullscreen = not is_fullscreen
    flags = pygame.FULLSCREEN | pygame.SCALED if is_fullscreen else pygame.SCALED
    okno = pygame.display.set_mode((sirka_okna, vyska_okna), flags)

def render_se_stinem(text, font, barva, pos):
    okno.blit(font.render(text, True, (0, 0, 0)), (pos[0] + 2, pos[1] + 2))
    okno.blit(font.render(text, True, barva), pos)

def vykresli_ui(skore, rekord):
    zobrazene_best = max(skore, rekord)
    barva_best = (0, 255, 0) if skore > rekord else (255, 215, 0)
    # PROHOZENO: High Score je nahoře
    render_se_stinem(f"HIGH SCORE: {zobrazene_best}", font_velky, barva_best, (20, 20))
    render_se_stinem(f"SCORE: {skore}", font_velky, (255, 255, 255), (20, 60))

# --- MENU SEKCE ---
def optionsmenu():
    global is_fullscreen
    reset_potvrzeno_cas = 0  
    while True:
        okno.blit(optionsfoto, (0, 0))
        okno.blit(back_b, (20, 460))
        mouse, click = pygame.mouse.get_pos(), pygame.mouse.get_pressed()
        
        reset_rect = pygame.Rect(60, 230, 350, 40)
        barva_res = (255, 255, 255) if reset_rect.collidepoint(mouse) else (0, 0, 0)
        if reset_rect.collidepoint(mouse) and click[0]:
            reset_highscore(); reset_potvrzeno_cas = pygame.time.get_ticks(); time.sleep(0.2)
        txt_res = font_options_label.render("RESET HIGH SCORE", True, barva_res)
        okno.blit(txt_res, (60, 230))
        if reset_potvrzeno_cas > 0 and pygame.time.get_ticks() - reset_potvrzeno_cas < 2000:
            okno.blit(font_options_label.render("DONE!", True, (0, 255, 0)), (60 + txt_res.get_width() + 15, 230))

        okno.blit(font_options_label.render("FULLSCREEN: ", True, (0, 0, 0)), (60, 280))
        stav, barva_zaklad = ("ON", (0, 255, 0)) if is_fullscreen else ("OFF", (255, 0, 0))
        toggle_rect = pygame.Rect(60 + 200, 276, 80, 40)
        barva_f = (255, 255, 255) if toggle_rect.collidepoint(mouse) else barva_zaklad
        if toggle_rect.collidepoint(mouse) and click[0]: toggle_fullscreen(); time.sleep(0.2)
        okno.blit(font_options_toggle.render(stav, True, barva_f), (60 + 200, 276))

        if 20 < mouse[0] < 100 and 460 < mouse[1] < 540:
            okno.blit(back_b2, (20, 460))
            if click[0]: return

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE: return
        pygame.display.update()

def paused():
    pygame.mixer.music.pause()
    while True:
        okno.blit(pausefoto, (0, 0))
        okno.blit(cont_b, (519, 392))
        okno.blit(rest_b, (533, 438))
        okno.blit(opt_b, (533, 480))
        okno.blit(quit_b, (580, 525))
        mouse, click = pygame.mouse.get_pos(), pygame.mouse.get_pressed()
        
        if 519 < mouse[0] < 740 and 392 < mouse[1] < 430:
            okno.blit(cont_b2, (519, 392))
            if click[0]: pygame.mixer.music.unpause(); return
        if 533 < mouse[0] < 730 and 438 < mouse[1] < 475:
            okno.blit(rest_b2, (533, 438))
            if click[0]: gameloop()
        if 533 < mouse[0] < 730 and 480 < mouse[1] < 515:
            okno.blit(opt_b2, (533, 480))
            if click[0]: optionsmenu()
        if 580 < mouse[0] < 690 and 525 < mouse[1] < 560:
            okno.blit(quit_b2, (580, 525))
            if click[0]: pygame.quit(); sys.exit()

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE: 
                pygame.mixer.music.unpause(); return
        pygame.display.update()

def crash_animace(ax, ay, skore):
    pygame.mixer.music.stop()
    if crash_sound:
        crash_sound.play() # Přidán zvuk při crashi
    spravuj_highscore(skore)
    okno.blit(crashexploze, (ax - 40, ay - 20))
    txt = pygame.transform.scale(crashfoto, (360, 90))
    okno.blit(txt, (sirka_okna // 2 - 180, vyska_okna // 2 - 45))
    pygame.display.update(); time.sleep(2); gameloop()

# --- HLAVNÍ HERNÍ SMYČKA ---
def gameloop():
    autoX, autoY = 435, 460
    rychlostX = 0
    sil_y1, sil_y2 = 0, -600
    sil_speed = 8
    pocet = 0
    nejlepsi = spravuj_highscore() # Načtení rekordu na startu
    
    L1, L2, P1, P2 = 145, 270, 430, 580
    pruhy = [L1, L2, P1, P2]
    
    # [x, y, obrazek, motor_rychlost, je_protismer]
    o1 = [L1, -200, f2_proto, 5, True]
    o2 = [L2, -600, f3_proto, 3, True]
    o3 = [P1, -400, f4, 4, False]
    o4 = [P2, -800, f5, 2, False]
    objekty = [o1, o2, o3, o4]

    try: pygame.mixer.music.play(-1)
    except: pass

    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_LEFT: rychlostX = -8
                if ev.key == pygame.K_RIGHT: rychlostX = 8
                if ev.key == pygame.K_ESCAPE: paused()
                if ev.key == pygame.K_f: toggle_fullscreen()
            if ev.type == pygame.KEYUP:
                if ev.key in (pygame.K_LEFT, pygame.K_RIGHT): rychlostX = 0

        autoX += rychlostX
        sil_y1 += sil_speed
        sil_y2 += sil_speed
        if sil_y1 >= 600: sil_y1 = sil_y2 - 600
        if sil_y2 >= 600: sil_y2 = sil_y1 - 600

        # Kreslení prostředí
        okno.blit(silnice, (100, sil_y1))
        okno.blit(silnice, (100, sil_y2))
        okno.blit(trava1, (0, 0))
        okno.blit(trava2, (700, 0))

        for obj in objekty:
            # Inteligentní odstup (tempomat)
            for jine in objekty:
                if obj != jine and obj[0] == jine[0]:
                    vzdal = jine[1] - obj[1]
                    if 0 < vzdal < 150: obj[3] = jine[3]

            # Pohyb překážek
            if obj[4]: obj[1] += (sil_speed + obj[3])
            else: obj[1] += (sil_speed - obj[3])

            okno.blit(obj[2], (obj[0], obj[1]))

            # Reset auta (Logika průjezdnosti)
            if obj[1] > 600:
                pocet += 1
                if pocet % 10 == 0: sil_speed += 0.5
                pokusy = 0
                while pokusy < 20:
                    tx, ty = random.choice(pruhy), random.randint(-500, -150)
                    v_ok, h_ok = True, True
                    obsazeno = {tx}
                    for j in objekty:
                        if obj != j:
                            if j[0] == tx and abs(j[1] - ty) < 200: v_ok = False
                            if abs(j[1] - ty) < 130: obsazeno.add(j[0])
                    if v_ok and len(obsazeno) < 4: # Vždy volný aspoň jeden pruh
                        obj[0], obj[1] = tx, ty
                        break
                    pokusy += 1
                
                # Vzhled a rychlost podle směru
                if obj[0] < 400: # Protisměr
                    obj[2], obj[4], obj[3] = random.choice([f2_proto, f3_proto, f6_proto]), True, random.randint(3, 6)
                else: # Tvůj směr
                    obj[2], obj[4], obj[3] = random.choice([f4, f5]), False, random.randint(1, 3)

            # Detekce kolize
            h_rect = pygame.Rect(autoX + 12, autoY + 12, sirka_a - 24, vyska_a - 24)
            o_rect = pygame.Rect(obj[0] + 12, obj[1] + 12, sirka_a - 24, vyska_a - 24)
            if h_rect.colliderect(o_rect): crash_animace(autoX, autoY, pocet)

        # Náraz do trávy
        if autoX < 100 or autoX > 700 - sirka_a: crash_animace(autoX, autoY, pocet)

        okno.blit(fotoauta, (autoX, autoY))
        
        # UI Tlačítko pauzy a skóre
        mouse, click = pygame.mouse.get_pos(), pygame.mouse.get_pressed()
        if 720 < mouse[0] < 780 and 10 < mouse[1] < 70:
            okno.blit(pausetext2, (720, 10))
            if click[0]: paused()
        else: okno.blit(pausetext, (720, 10))

        vykresli_ui(pocet, nejlepsi)
        
        pygame.display.update()
        hodiny.tick(60)

def mainmenu():
    pygame.mixer.music.stop()
    while True:
        okno.blit(menufoto, (0, 0))
        okno.blit(play_b, (550, 390)); okno.blit(opt_b, (510, 440)); okno.blit(quit_b, (550, 490))
        mouse, click = pygame.mouse.get_pos(), pygame.mouse.get_pressed()
        
        if 550 < mouse[0] < 670 and 390 < mouse[1] < 435:
            okno.blit(play_b2, (550, 390))
            if click[0]: gameloop()
        if 510 < mouse[0] < 710 and 440 < mouse[1] < 480:
            okno.blit(opt_b2, (510, 440))
            if click[0]: optionsmenu()
        if 550 < mouse[0] < 660 and 490 < mouse[1] < 530:
            okno.blit(quit_b2, (550, 490))
            if click[0]: pygame.quit(); sys.exit()

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
        pygame.display.update()

if __name__ == "__main__":
    mainmenu()