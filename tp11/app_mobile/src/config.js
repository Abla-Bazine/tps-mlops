// Adresse et cle de l'API : le seul fichier qui change selon l'endroit ou tourne l'application.
//   navigateur du poste (npm run web) : http://localhost:8010
//   emulateur Android                 : http://10.0.2.2:8010
//   telephone sur le meme wifi        : http://IP_DU_POSTE:8010
// Port 8010 au lieu de 8000 : sur ce poste, 8000 est occupe par un autre conteneur (Airbyte).
export const API = { url: 'http://localhost:8010', cle: 'cle-app-mobile-tp11' };
