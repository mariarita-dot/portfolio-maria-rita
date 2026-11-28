# Portfólio 3D: quarto (livros, gatos, plantas e anime)

Quarto isométrico em 3D (Blender) mostrado num site com Three.js. Dá para girar, mover e dar zoom no quarto.
Passando o mouse (ou clicando) no computador CRT, a câmera entra na tela e abre um desktop estilo XP com o portfólio.

## Estrutura

```
blender/
  build_room.py      script que constrói o quarto inteiro e exporta o .glb
  make_textures.py   gera os pôsteres, o cobertor e o papel de parede (arte original)
  textures/          PNGs usados no modelo (troque por imagens suas, mesmo nome)
  quarto.blend       arquivo do Blender pronto (texturas embutidas)
  meus-modelos/      seus modelos (.blend originais + renders)
  preview_render.png render de exemplo
web/
  index.html, style.css, app.js        quarto 3D + desktop XP
  portfolio.html, portfolio.css/.js    portfólio formal (PT/EN)
  data.js            <- SEUS DADOS (já preenchido com o CV, sem a Concentrix)
  assets/curriculo-maria-rita.pdf  currículo sem a Concentrix (fonte editável: curriculo-fonte.html)
  assets/room.glb    modelo exportado do Blender
  assets/wallpaper_xp.png
  vendor/three/      Three.js 0.160 (local, funciona offline)
```

## Rodar o site

O navegador não carrega o .glb abrindo o arquivo direto (file://), então use um servidor local:

```
cd web
python -m http.server 8000
```
e abra http://localhost:8000. Para publicar, suba a pasta `web/` no GitHub Pages, Netlify ou Vercel.

## Personalizar

- **Seus dados:** edite `web/data.js`. Tudo entre [colchetes] é placeholder. Foto: coloque em `web/assets/` e preencha `avatar`. Currículo: PDF em `web/assets/` e preencha `curriculo`.
- **Pôsteres:** troque os PNGs em `blender/textures/` (mesmos nomes) e rode o build de novo.
- **Mexer no quarto:** abra `quarto.blend`, edite à vontade e exporte em File > Export > glTF 2.0 (.glb) para `web/assets/room.glb`. Mantenha o objeto da tela com o nome `CRT_Screen` (é o que o site usa para o zoom).
- **Recriar tudo do zero pelo script:**
  ```
  python blender/make_textures.py          # precisa de Pillow
  blender --background --python blender/build_room.py
  ```

## Controles

- Arrastar: girar · Botão direito / dois dedos: mover · Roda: zoom
- Mouse parado no computador (0,7 s) ou clique: abre o desktop
- Esc, "↩ quarto" ou Iniciar > Desligar: volta para o quarto
