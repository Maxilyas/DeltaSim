# Publier DeltaSim

Une fois les réglages faits, publier tient en un geste : fusionner sur `main` une version qui porte un nouveau numéro. GitHub refait l’archive, la contrôle, crée la version et l’envoie à CurseForge.

Les pages de CurseForge qui demandent une connexion n’ont pas été vues. Leurs noms viennent de sa documentation, lue le 22 décembre 2026. Si un bouton s’appelle autrement, fie-toi au sens.

## 1. Le dépôt est public

Il l’est depuis le 22 décembre 2026. Tout le monde peut lire le code et son historique.

- Les images dans le texte de la fiche s’affichent seules : elles viennent de `main`.
- Le temps de calcul de GitHub est gratuit.
- Tu peux demander à valider chaque envoi d’un clic : voir [les réglages facultatifs](#5-les-réglages-facultatifs).
- La clé de CurseForge reste secrète : GitHub ne la montre à personne, et ne la donne pas aux copies du dépôt.

## 2. Créer la fiche

1. Ouvre la [création de projet](https://authors.curseforge.com/#/projects/create/choose-game) et choisis **World of Warcraft**.
2. Recopie [les champs](CURSEFORGE.md#les-champs). Le logo est `docs/media/deltasim.png`. Licence : **MIT License**.
3. Description : garde l’éditeur **WYSIWYG**, ouvre sa vue du code HTML et colle tout [page.html](curseforge/page.html). Sur GitHub, le bouton **Copy raw file** copie le fichier entier.
4. Onglet **Images** : la vidéo de YouTube si tu l’as mise en ligne, puis les neuf images, dans l’ordre, [titres et légendes](CURSEFORGE.md#les-images) compris.

Un modérateur regarde la fiche dès qu’elle a un fichier. GitHub l’envoie à l’étape 4. S’il se fait refuser tant que la fiche n’est pas approuvée, envoie-le une fois à la main : onglet **Files**, **Upload file**, avec le ZIP de la page **Releases** de GitHub.

## 3. Le numéro et la clé

1. **Le numéro du projet** est dans l’adresse de sa page, dans la console des auteurs.
2. **La clé** se crée sur la page [API Tokens](https://authors.curseforge.com/#/settings/api-tokens). Elle permet de publier à ta place : ne la colle ni dans une discussion, ni dans un fichier. Claude n’en a jamais besoin.
3. Sur GitHub, dans DeltaSim : **Settings**, **Secrets and variables**, **Actions**.
   - Onglet **Secrets**, **New repository secret**. Name : `CF_API_KEY`. Secret : la clé. Puis **Add secret**.
   - Onglet **Variables**, **New repository variable**. Name : `CF_PROJECT_ID`. Value : le numéro. Puis **Add variable**.

## 4. Publier

**La première fois.** Onglet **Actions**, **Publier DeltaSim**, **Run workflow**. Coche **Répétition**, puis **Run workflow** : tout se fait, rien ne part. C’est vert ? Recommence sans cocher.

**Ensuite.** Fusionne sur `main`. Nouveau numéro de version : la publication part seule. Même numéro : rien ne se passe.

**La version du jeu.** La fiche n’annonce que celle que tout le monde joue : le premier numéro de la ligne `## Interface` du manifeste, 16001 pour la 1.60.1. Les suivants sont des royaumes de test : l’addon s’y charge, CurseForge n’en sait rien. Quand l’un d’eux passe en ligne, son numéro vient en premier. `python tests/client_api.py` compare ce premier numéro au [client en ligne](https://github.com/Gethe/wow-ui-source/tree/forever).

La page du travail dit ce qui est parti. Le fichier attend alors la modération de CurseForge. Sans clé ou sans numéro, la version se crée sur GitHub, rien ne part chez CurseForge, et le travail reste vert. Chaque version a besoin de [son changelog](CURSEFORGE.md) : s’il manque, le travail s’arrête et le dit.

## 5. Les réglages facultatifs

Dans le même onglet **Variables** :

| Nom | Valeur | Effet |
| --- | --- | --- |
| `CF_RELEASE_TYPE` | `release` | Passe de bêta à stable. En bêta, l’application ne propose le fichier qu’aux joueurs qui acceptent les bêtas |
| `CF_MANUAL_RELEASE` | `true` | Une fois approuvé, le fichier attend sur CurseForge que tu le publies toi-même |

**Ton clic sur GitHub avant l’envoi.** **Settings**, **Environments**, **curseforge** (ou **New environment** avec ce nom), coche **Required reviewers**, choisis-toi, **Save protection rules**. Le travail t’attendra : **Review deployments**, puis **Approve and deploy**. Les versions suivantes attendent ta réponse.

## 6. Arrêter ou revenir en arrière

| Tu veux… | Fais ceci |
| --- | --- |
| Tout arrêter | **Actions**, **Publier DeltaSim**, le menu à trois points, **Disable workflow** |
| Ne plus rien envoyer à CurseForge | Supprime le secret `CF_API_KEY`. GitHub continue seul |
| Retirer une mauvaise version | Sur CurseForge, onglet **Files**, archive le fichier. Tu peux le restaurer |
| La corriger | Fusionne une version avec un nouveau numéro. Un numéro ne sert qu’une fois |
| Relancer après une panne | Ouvre le travail rouge : **Re-run jobs**, **Re-run failed jobs** |

## 7. Changer la fiche plus tard

L’envoi automatique ne porte que le fichier de l’addon. Le résumé, la description et les images se changent à la main, dans la console des auteurs :

1. **Résumé** : le champ Summary, à recopier depuis [les champs](CURSEFORGE.md#les-champs).
2. **Description** : ouvre la vue du code HTML, efface tout, colle [page.html](curseforge/page.html).
3. **Vidéo** : mets-la sur YouTube, puis donne son adresse à l’onglet **Images**.
4. **Images** : efface les anciennes, envoie les nouvelles dans l’ordre.

## 8. Tes captures en jeu

Les images et la vidéo sont dessinées hors du jeu. Une vraie capture prouve ce qu’elles promettent : une ou deux suffisent, ajoutées à la suite. Donne-les à Claude, il les cadre et les titre.

- Plein écran, 1920 × 1080 au moins, en PNG. Un client en anglais, puisque les joueurs lisent l’anglais d’abord.
- Attends la fin des calculs : plus de « … » là où tu montres.
- **Aucun nom de joueur.** Réduis la discussion, quitte le groupe, éloigne-toi des autres, puis recadre sur les fenêtres de DeltaSim. Ton nom est écrit en haut de la fenêtre du personnage : coupe-le.
- **Alt + Z** cache aussi DeltaSim. Il ne sert donc à rien ici.

Par ordre d’utilité :

| Ce qu’il faut voir | Où |
| --- | --- |
| L’infobulle d’une pièce bleue qui est mieux, et les flèches vertes | Tes sacs ouverts |
| La flèche sur la récompense à prendre | Une quête à plusieurs récompenses |
| Un emplacement avec des pièces faciles, moyennes et difficiles | Équipement, un emplacement |
| La carte, tous les nombres arrivés | Objectifs |
