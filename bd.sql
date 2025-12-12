CREATE TABLE morpion(
   id_morpion INT,
   nom_morpion VARCHAR(50),
   image VARCHAR(50),
   pv INT,
   pm INT,
   pa INT,
   pr INT,
   PRIMARY KEY(id_morpion)
);

CREATE TABLE equipe(
   id_equipe INT,
   nom_eq VARCHAR(50),
   couleur VARCHAR(50),
   data_creation timestamp,
   nb_morpions INT,
   PRIMARY KEY(id_equipe)
);

CREATE TABLE config(
   id_config INT,
   taille INT,
   date_config timestamp,
   max_tours INT,
   PRIMARY KEY(id_config)
);

CREATE TABLE partie(
   id_partie INT,
   date_debut timestamp,
   date_fin timestamp,
   id_eq_gagnante INT,
   id_config INT NOT NULL,
   PRIMARY KEY(id_partie),
   FOREIGN KEY(id_config) REFERENCES config(id_config)
);

CREATE TABLE journal(
   id_journal INT,
   date_action timestamp,
   action VARCHAR(50),
   id_partie INT NOT NULL,
   PRIMARY KEY(id_journal),
   FOREIGN KEY(id_partie) REFERENCES partie(id_partie)
);

CREATE TABLE compose(
   id_morpion INT,
   id_equipe INT,
   PRIMARY KEY(id_morpion, id_equipe),
   FOREIGN KEY(id_morpion) REFERENCES morpion(id_morpion),
   FOREIGN KEY(id_equipe) REFERENCES equipe(id_equipe)
);

CREATE TABLE oppose(
   id_equipe INT,
   id_partie INT,
   num_eq INT,
   PRIMARY KEY(id_equipe, id_partie),
   FOREIGN KEY(id_equipe) REFERENCES equipe(id_equipe),
   FOREIGN KEY(id_partie) REFERENCES partie(id_partie)
);

CREATE TABLE partie_n(
   grille_taille INT,
   ligne INT,
   colonne INT,
   id_morpion INT,
   id_equipe INT,
   etat VARCHAR(50),
   PRIMARY KEY(grille_taille, ligne, colonne),
   FOREIGN KEY(id_morpion) REFERENCES morpion(id_morpion),
   FOREIGN KEY(id_equipe) REFERENCES equipe(id_equipe)
);




morpion = (id_morpion INT, nom_morpion VARCHAR(50), image VARCHAR(50), pv INT, pm INT, pa INT, pr INT);
equipe = (id_equipe VARCHAR(50), nom_eq VARCHAR(50), couleur VARCHAR(50), data_creation DATETIME, nb_morpions INT);
config = (id_config INT, taille INT, date_config DATETIME, max_tours INT);
partie = (id_partie INT, date_debut DATETIME, date_fin DATETIME, id_eq_gagnante INT, #id_config);
journal = (id_journal INT, date_action DATETIME, action VARCHAR(50), #id_partie);
compose = (#id_morpion, #id_equipe);
oppose = (#id_equipe, #id_partie, num_eq INT);

