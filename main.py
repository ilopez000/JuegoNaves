import pygame
import random

# --- 1. Inicialització i Configuració Bàsica ---
pygame.init()
pygame.mixer.init()  # Inicialitzem el mòdul de so

# Configuració de la finestra
AMPLE = 800
ALTURA = 600
finestra = pygame.display.set_mode((AMPLE, ALTURA))
pygame.display.set_caption("Invasors de l'Espai (Versió OOP)")

# Rellotge per controlar els FPS
rellotge = pygame.time.Clock()

# Colors (RGB)
NEGRE = (0, 0, 0)
BLANC = (255, 255, 255)
VERMELL = (255, 0, 0)
VERD = (0, 255, 0)

# --- Càrrega d'Assets (Gràfics i So - Fase 2) ---
# Embolcallem amb 'try...except' per si falten fitxers
try:
    # Gràfics
    fons_img = pygame.image.load("img/fons.jpg").convert()
    nau_img = pygame.image.load("img/nau.png").convert_alpha()
    enemic_img = pygame.image.load("img/enemic.png").convert_alpha()
    bala_img = pygame.image.load("img/bala.png").convert_alpha()

    # Sons
    tret_so = pygame.mixer.Sound("snd/tret.wav")
    explosio_so = pygame.mixer.Sound("snd/explosio.wav")
    tret_so.set_volume(0.4)
    explosio_so.set_volume(0.3)

except pygame.error as e:
    print(f"Error carregant assets: {e}")
    pygame.quit()
    exit()

# --- Definicions del Joc (Valors Base) ---
enemic_velocitat_base = 1.5
temps_ultim_enemic = 0
CADENCIA_ENEMICS_INICIAL = 1200
cadencia_enemics_actual = CADENCIA_ENEMICS_INICIAL
CADENCIA_TRET = 250  # 4 trets per segon

# Sistema de Puntuació i Text
puntuacio = 0
vides = 3  # Les vides ara les gestiona la nau, però les mantenim aquí per la UI
font = pygame.font.Font(None, 36)


# --- 2. Definició de Classes (OOP - Fase 3) ---

class Nau(pygame.sprite.Sprite):
    """ Classe per al jugador (nau) """

    def __init__(self):
        super().__init__()
        self.image = nau_img
        self.rect = self.image.get_rect()

        # Posicionem la nau
        self.rect.centerx = AMPLE // 2
        self.rect.bottom = ALTURA - 70

        self.velocitat = 7
        self.vides = 3
        self.temps_ultim_tret = 0

    def update(self):
        """ Actualitza la posició de la nau basada en l'input """
        tecles = pygame.key.get_pressed()
        if tecles[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.velocitat
        if tecles[pygame.K_RIGHT] and self.rect.right < AMPLE:
            self.rect.x += self.velocitat

    def disparar(self, temps_actual):
        """ Crea una nova bala si la cadència ho permet """
        if temps_actual - self.temps_ultim_tret > CADENCIA_TRET:
            self.temps_ultim_tret = temps_actual

            # Creem la bala i l'afegim als grups
            bala = Bala(self.rect.centerx, self.rect.top)
            tots_els_sprites.add(bala)
            bales.add(bala)

            tret_so.play()


class Enemic(pygame.sprite.Sprite):
    """ Classe per als enemics """

    def __init__(self):
        global puntuacio  # Accedim a la puntuació global per la velocitat

        super().__init__()
        self.image = enemic_img
        self.rect = self.image.get_rect()

        # Posició inicial aleatòria a la part superior
        self.rect.x = random.randint(0, AMPLE - self.rect.width)
        self.rect.y = 50

        # Velocitat basada en la puntuació
        self.velocitat_y = enemic_velocitat_base + (puntuacio // 100) * 0.2

    def update(self):
        """ Mou l'enemic cap avall i el destrueix si surt """
        global vides, game_over  # Accés a variables globals

        self.rect.y += self.velocitat_y

        # Auto-destrucció si surt de la pantalla
        if self.rect.top > ALTURA:
            vides -= 1
            if vides <= 0:
                game_over = True
            self.kill()  # Elimina el sprite de tots els grups


class Bala(pygame.sprite.Sprite):
    """ Classe per a les bales """

    def __init__(self, x, y):
        super().__init__()
        self.image = bala_img
        self.rect = self.image.get_rect()

        # Posició inicial (passada per la nau)
        self.rect.centerx = x
        self.rect.bottom = y
        self.velocitat_y = 10

    def update(self):
        """ Mou la bala cap amunt i la destrueix si surt """
        self.rect.y -= self.velocitat_y

        # Auto-destrucció si surt de la pantalla
        if self.rect.bottom < 0:
            self.kill()


# --- 2. Creació de Grups de Sprites i Objectes ---
tots_els_sprites = pygame.sprite.Group()
enemics = pygame.sprite.Group()
bales = pygame.sprite.Group()

# Creem la instància (objecte) de la Nau
nau = Nau()
tots_els_sprites.add(nau)  # Afegim la nau al grup principal
vides = nau.vides  # Sincronitzem les vides globals amb les de la nau

# --- 3. Bucle Principal del Joc ---
executant = True
game_over = False

while executant:

    # 3.1. Gestió d'Esdeveniments (Inputs)
    temps_actual = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            executant = False

    # --- LÒGICA DE GAME OVER ---
    if game_over:
        finestra.fill(NEGRE)
        text_final = font.render(f"GAME OVER - Puntuació final: {puntuacio}", True, VERMELL)
        text_rect = text_final.get_rect(center=(AMPLE / 2, ALTURA / 2))
        finestra.blit(text_final, text_rect)
        pygame.display.flip()

        # Esperem una mica abans de sortir o reiniciar (opcional)
        pygame.time.wait(3000)
        # executant = False # Descomentar per sortir automàticament
        continue  # Saltem la resta del bucle si és game over

    # --- 3.2. Lògica del Joc (Només si 'game_over' és False) ---

    # Aparició constant d'enemics
    if temps_actual - temps_ultim_enemic > cadencia_enemics_actual:
        temps_ultim_enemic = temps_actual

        nou_enemic = Enemic()  # Creem un objecte Enemic
        tots_els_sprites.add(nou_enemic)
        enemics.add(nou_enemic)

        # Augmentem la dificultat
        if cadencia_enemics_actual > 200:
            cadencia_enemics_actual -= 10

            # Gestió del tret (delegat a la nau)
    tecles = pygame.key.get_pressed()
    if tecles[pygame.K_SPACE]:
        nau.disparar(temps_actual)

    # ACTUALITZACIÓ DE TOTS ELS SPRITES
    # Això crida automàticament .update() a:
    # 1. La Nau (per moure-la)
    # 2. Tots els Enemics (per moure'ls)
    # 3. Totes les Bales (per moure-les)
    tots_els_sprites.update()

    # GESTIÓ DE COL·LISIONS (Fase 3)

    # Col·lisions Bala <-> Enemic
    # groupcollide(grup1, grup2, dokill1, dokill2)
    # dokill=True elimina el sprite automàticament
    colisions_enemics = pygame.sprite.groupcollide(bales, enemics, True, True)

    for enemic_impactat_llista in colisions_enemics.values():
        puntuacio += 10 * len(enemic_impactat_llista)
        explosio_so.play()

    # Col·lisions Enemic <-> Nau
    # spritecollide(sprite, grup, dokill)
    colisions_nau = pygame.sprite.spritecollide(nau, enemics, True)  # True esborra l'enemic

    if colisions_nau:
        vides -= len(colisions_nau)
        explosio_so.play()
        if vides <= 0:
            game_over = True

    # 3.3. Dibuixar a la pantalla (Render)

    # Dibuixem el fons
    finestra.blit(fons_img, (0, 0))

    # DIBUIXEM TOTS ELS SPRITES
    # Pygame dibuixa tots els sprites del grup
    tots_els_sprites.draw(finestra)

    # Dibuixar Text (UI)
    text_puntuacio = font.render(f"Puntuació: {puntuacio}", True, BLANC)
    text_vides = font.render(f"Vides: {vides}", True, BLANC)
    finestra.blit(text_puntuacio, (10, 10))
    finestra.blit(text_vides, (AMPLE - 150, 10))

    # 3.4. Actualitzar la Pantalla
    pygame.display.flip()

    # 3.5. Controlar els FPS
    rellotge.tick(60)

# --- 4. Finalització ---
pygame.quit()