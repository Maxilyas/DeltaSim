"""The film, the animation and the pictures of the CurseForge page, in one command.

    python tools/promo/promo.py gallery      docs/curseforge/1-….jpg to 9-….jpg, and those of the French text
    python tools/promo/promo.py animation    docs/media/en/deltasim.gif and docs/media/deltasim.gif, for the page and the README
    python tools/promo/promo.py film         apercus/promo/deltasim-en.mp4 and -fr.mp4, 1920 x 1080, 60 images a second. Not in the
                                             repository: too heavy. Ten minutes, needs numpy.

icons.js paints the icons, shots.py asks the addon for its windows, words and numbers, stage.html plays them, film.js takes the
pictures in Chromium (Node and Playwright), sound.py makes the sound. Nothing comes from Blizzard. The fonts are those of
tools/preview_fonts.sh. Add "again" to keep the answers of the last run: only the staging has changed."""
import shutil,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=ROOT/'apercus/promo'
# file, title and caption to copy, then what they say in French. docs/CURSEFORGE.md repeats them.
GALLERY=[
    ('1-hover','Is it better? Just hover it.','One sentence, one bar, and by how much. That is the whole addon, if that is all you want.','C’est mieux ? Survole-le, c’est tout. Une phrase, une barre, et de combien. Tu peux t’arrêter là.'),
    ('2-verdict','Better. Worse. Too close to call.','Green, red or amber: you know at a glance. The dark part of the bar is the margin of error.','Mieux, moins bien, trop proche. Vert, rouge ou ambre : tu sais d’un coup d’œil. La partie sombre de la barre est la marge d’erreur.'),
    ('3-arrows','The green arrow finds it for you','In your bags, on the quest reward to take, on the item that is worth a roll.','La flèche verte le trouve pour toi. Dans tes sacs, sur la récompense à prendre, sur l’objet qui vaut un jet.'),
    ('4-outfits','One item, all your outfits','Bad for your damage, best for your healing? One line for each outfit that you saved in the game.','Un objet, toutes tes tenues. Mauvais pour tes dégâts, le meilleur pour tes soins ? Une ligne pour chaque tenue enregistrée dans le jeu.'),
    ('5-window','Want to go further? Type /dsim','Behind the tooltip, a complete gear and talent optimizer. Inside the game, nothing to copy.','Envie d’aller plus loin ? Tape /dsim. Derrière l’infobulle, un optimiseur complet de tenue et de talents, dans le jeu.'),
    ('6-upgrades','Every upgrade, from easy to hard','Your item is at zero. Higher brings more, further right is harder to get.','Chaque amélioration, du facile au dur. Ta pièce est à zéro. Plus haut rapporte plus, plus à droite est plus dur à obtenir.'),
    ('7-map','Know where to go','Quests, dungeons, crafting, raids: the next stop that pays, based on the bosses you already killed.','Sache où aller. Quêtes, donjons, artisanat, raids : l’étape qui rapporte, selon les boss que tu as déjà tués.'),
    ('8-talents','Find your best talents','Tested on your own gear, in simulated fights: the points to remove, the points to add, the gain.','Trouve tes meilleurs talents. Testés sur ta tenue, dans des combats simulés : les points à retirer, ceux à mettre, le gain.'),
    ('9-classes','All nine classes, level 1 to 60','DPS from level 10, in beta until 60. At 60, tanks see how much longer they live, healers what their mana can heal.','Les neuf classes, du niveau 1 au 60. Un DPS dès le niveau 10, en bêta jusqu’au 60. Au 60, un tank voit combien de temps il tient en plus, un soigneur ce que sa mana peut soigner.'),
]
FRENCH=('4-outfits','5-window')     # the pictures of the French text
def run(*a):subprocess.run([str(q) for q in a],cwd=ROOT,check=True)
def main():
    what=[a for a in sys.argv[1:] if a in ('gallery','animation','film')] or ['gallery','animation'];OUT.mkdir(parents=True,exist_ok=True)
    if 'again' not in sys.argv:
        run('node',HERE/'icons.js',OUT);run(sys.executable,HERE/'shots.py',OUT)
    film=lambda *a:run('node',HERE/'film.js',OUT,*a)
    if 'gallery' in what:
        page=ROOT/'docs/curseforge';film('gallery','en',page);film('gallery','fr',OUT/'gallery-fr');(page/'fr').mkdir(exist_ok=True)
        for n in FRENCH:shutil.copy(OUT/'gallery-fr'/(n+'.jpg'),page/'fr')
    if 'animation' in what:
        film('loop','en',ROOT/'docs/media/en/deltasim.gif');film('loop','fr',ROOT/'docs/media/deltasim.gif',192)     # longer words: under 2 MB with fewer colours
    if 'film' in what:
        run(sys.executable,HERE/'sound.py',OUT/'sound.wav')
        for language in ('en','fr'):
            film('film',language,OUT/'mute.mp4')            # 200 MB with its grain: too heavy for a telephone
            run('ffmpeg','-loglevel','error','-y','-i',OUT/'mute.mp4','-i',OUT/'sound.wav','-c:v','libx264','-preset','medium','-crf','21','-x264-params','aq-mode=3','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','120','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',OUT/('deltasim-%s.mp4'%language))
if __name__=='__main__':main()
