# Corvées des enfants pour Home Assistant

Répartit équitablement deux corvées entre deux enfants :

- **Mise de table** : on coche les repas de la semaine, un bouton tire au sort qui met la table à chaque repas. L'enfant qui l'a le moins fait passe en priorité, et ce n'est jamais le même midi et soir d'une même journée.
- **Lave-vaisselle** : l'écran indique à qui c'est le tour. Quand c'est fait, on appuie sur le bouton de l'enfant et le tour passe à l'autre.

Ce n'est ni un add-on ni une intégration HACS : ce sont trois fichiers à copier.

| Fichier | Rôle |
|---|---|
| `packages/corvees.yaml` | compteurs, cases à cocher, capteurs et scripts |
| `pyscript/corvees.py` | tirage au sort de la semaine |
| `dashboard/vue-corvees.yaml` | vue du tableau de bord |

Testé avec Home Assistant 2026.12.3 et pyscript.

## Prérequis

- Un accès aux fichiers de `/config` (add-on *File editor*, *Studio Code Server* ou *Samba*).
- [HACS](https://hacs.xyz), pour installer :
  - l'intégration [pyscript](https://github.com/custom-components/pyscript) ;
  - la carte [flex-table-card](https://github.com/custom-cards/flex-table-card) (tableau de la semaine) ;
  - la carte [card-mod](https://github.com/thomasloven/lovelace-card-mod) (mise en valeur de l'enfant dont c'est le tour).

## Installation

### 1. Mettre vos prénoms

Les fichiers utilisent **Alice** et **Bob**. Dans les trois fichiers, remplacez partout, en respectant la casse :

- `Alice` et `alice` par le premier prénom (`Léo` → `Leo` et `leo`) ;
- `Bob` et `bob` par le second.

**Sans accent, espace ni tiret** : les prénoms servent à former les noms d'entités. Sous Linux, depuis le dossier du dépôt :

```bash
sed -i 's/Alice/Leo/g; s/alice/leo/g; s/Bob/Zoe/g; s/bob/zoe/g' \
  packages/corvees.yaml pyscript/corvees.py dashboard/vue-corvees.yaml
```

### 2. Copier les fichiers

- `packages/corvees.yaml` → `/config/packages/corvees.yaml`
- `pyscript/corvees.py` → `/config/pyscript/corvees.py`

Créez les dossiers `packages` et `pyscript` s'ils n'existent pas.

### 3. Modifier `configuration.yaml`

Ajoutez ces lignes. Si `homeassistant:` existe déjà, ajoutez seulement la ligne `packages` dessous. Si pyscript a déjà été ajouté depuis l'interface, ne mettez pas la ligne `pyscript:`.

```yaml
homeassistant:
  packages: !include_dir_named packages

pyscript:
```

### 4. Redémarrer

*Outils de développement → YAML → Vérifier la configuration*, puis redémarrez Home Assistant complètement.

### 5. Ajouter la vue

1. Ouvrez le tableau de bord, puis le crayon (modifier).
2. Ajoutez une vue avec **+**.
3. Dans la fenêtre de la vue, menu **⋮ → Modifier en YAML**.
4. Remplacez le contenu par celui de `dashboard/vue-corvees.yaml` et enregistrez.

## Utilisation

**Mise de table**

1. Cochez les repas où il faut mettre la table (**Tout cocher**, puis décochez les absences).
2. Appuyez sur **Générer le planning**, une fois par semaine.

Chaque appui sur **Générer le planning** refait le tirage de la semaine en cours **et ajoute les repas aux compteurs**. Si vous le relancez dans la même semaine, les repas sont donc comptés deux fois.

**Lave-vaisselle** : l'enfant dont c'est le tour est encadré. Appuyez sur « … a fait » quand c'est rangé. À égalité, c'est le tour de celui qui ne l'a pas fait en dernier.

### Générer le planning automatiquement (facultatif)

Par exemple, le lundi à 6 h :

```yaml
automation:
  - alias: Planning des corvées
    triggers:
      - trigger: time
        at: "06:00:00"
    conditions:
      - condition: time
        weekday: [mon]
    actions:
      - action: script.generer_semaine
```

## Limites

- Prévu pour **deux enfants**. Le tirage de la table accepte d'autres prénoms dans `CHILDREN` (avec un `counter.table_…` pour chacun), mais pas le lave-vaisselle.
- Le lave-vaisselle est suivi à la main : aucun appareil connecté n'est nécessaire.

## Dépannage

- **Le bouton « Générer le planning » ne fait rien** : vérifiez que l'action `pyscript.generer_planning_semaine` existe dans *Outils de développement → Actions*. Sinon, pyscript n'est pas chargé ou le fichier n'est pas dans `/config/pyscript/`.
- **« Custom element doesn't exist »** : flex-table-card ou card-mod n'est pas installée, ou le cache du navigateur est à vider.
- **Erreur de clé en double** : une entité du même nom (`lundi_midi`, `reset_compteurs`…) existe déjà chez vous ; renommez l'une des deux.
