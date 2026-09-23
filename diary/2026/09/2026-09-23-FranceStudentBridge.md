---
title: France Student Bridge - mise a niveau API et images
date: 2026-09-23
project: france-student-bridge
tags:
  - diary
  - api
  - openai
  - vision
  - image-generation
---

# France Student Bridge - mise a niveau API et images

## Fait

- Audit live de `ia.francestudent.org` et `api.francestudent.org` avec les identifiants de `.env`.
- Confirmation de `POST /user/login`, `/chats/agents`, `/chats`, `/chats/{chatId}`, la persistance des sessions et les flux SSE.
- Catalogue actualise : 13 agents actifs, tous testes en chat reel le 23/09/2026. Aucun 503 ni agent inactif observe.
- Correction du mapping OpenAI : IDs canoniques, noms France Student, IDs numeriques et alias historiques.
- Upload des images corrige vers `/files/upload`. `/filesv2` est actuellement bloque par le feature flag `2026_06_storage`.
- Vision OpenAI implementee pour `image_url` en URL HTTP(S) ou data URL base64, avec upload reel vers France Student.
- Generation d'images implementee sur `/v1/images/generations` par delegation a `image_generation_call`, stockage dans `storage/images/` et URL locale telechargeable.
- Authentification corrigee pour lire `FS_EMAIL`/`FS_PASSWORD` au moment du login.
- Tests unitaires : 10/10 OK. Validation live : `ALL-PASS` sur auth/modeles, chat JSON, chat SSE progressif, vision et generation.
- Image generee inspectee visuellement : cercle rouge plein centre sur fond blanc.

## Reste a faire

- [ ] Decider si les changements doivent etre commites.
- [ ] Surveiller le feature flag `2026_06_storage` si France Student reactive `/filesv2`.

## Blocage

- Aucun blocage fonctionnel.
- Les scripts globaux Diary/Obsidian references par `AGENTS.md` etaient introuvables; le journal local a ete ecrit directement au chemin du projet.
