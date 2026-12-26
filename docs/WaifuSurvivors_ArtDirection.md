# WaifuSurvivors — testes de direção artística (v2)

## Rode no Colab

1. Abra [ComfyUI_Colab_Limpo.ipynb](https://colab.research.google.com/github/BloomRX/ComfyUI_Colab/blob/main/notebooks/ComfyUI_Colab_Limpo.ipynb) da branch main.
2. Execute células 1–3; na célula 4 selecione os workflows pelo nome (`WaifuSurvivors_Concept.json`, `WaifuSurvivors_Concept_Compare.json` e `WaifuSurvivors_ArtDirection.json`).
3. Execute células 5–6. Na aba Workflows, abra o JSON atualizado. O seletor rgthree no topo permite ativar **um modo por vez**, sem atalhos.

## Concept original — baseline preservado

`WaifuSurvivors_Concept.json` permanece exatamente como antes da v2: 8 nós nativos, prompt único, 4 imagens por run e seed randomize. É o workflow que gerou os lotes de referência. O comparativo abaixo é um arquivo independente e não substitui o original.

## Concept_Compare: isolar o prompt global

- TESTE 1: global curto + descrição da personagem concatenados como texto, com um único CLIPTextEncode.
- TESTE 2: apenas descrição da personagem.
- Seed fixa 79808901960931, batch 4, 20 steps, CFG 5.5, Euler ancestral, scheduler normal, 768 × 1152. O negativo foi mantido do lote anterior para isolar o prompt global. A seed, o batch e os textos são compartilhados. Compare as posições equivalentes do batch; use batch 1–2 se faltar VRAM.
- Saídas: `survivors_concept_v2/com_global` e `survivors_concept_v2/sem_global`.

## ArtDirection: três entradas

- A: texto puro, checkpoint direto (sem IPAdapter).
- B: referência visual + prompt global e enquadramento de corpo inteiro, sem texto de identidade.
- C: mesma referência visual + prompt global + texto da personagem.
- B e C geram em canvas novo com apenas um IPAdapter PLUS de identidade, sem esticar a imagem de origem, sem VAEEncode e sem segundo adapter de estilo. São geração condicionada, não img2img pixel a pixel. A imagem deve ser carregada nos modos B/C; A não depende dela.
- Mesmo WAI v17, seed compartilhada, 20 steps, CFG 5.5, 768 × 1152; batch 1. Peso inicial 0.55, scaling V only, end 0.8; teste 0.40, 0.55, 0.70 separadamente. Não se trata de parâmetros validados visualmente.
- Saídas: `waifus_art_direction_v2/A_texto`, `B_imagem` e `C_imagem_texto`.

Primeiro compare Concept com/sem global. Só depois compare A/B/C. Valide a mesma direção artística em pelo menos três personagens diferentes. A arte principal aprovada é a fonte de gameplay/apresentação, produzidos separadamente.

## Dependências de terceiros

- [rgthree-comfy](https://github.com/rgthree/rgthree-comfy/tree/274be266c91a00b99123230ba6b7cba210e48fd5) — MIT; seletor virtual Fast Groups Muter. A restrição "always one" vale quando usada no seletor, não ao mudar manualmente o modo dos nós.
- [ComfyUI_IPAdapter_plus](https://github.com/cubiq/ComfyUI_IPAdapter_plus/tree/a0f451a5113cf9becb0847b92884cb10cbdec0ef) — GPL-3.0; loader e adapter já presentes no registry. Pesos CLIP Vision e IPAdapter permanecem no Drive.
- O instalador mantém a fonte fixada no cache `ComfyUI_Data/custom_nodes_cache` após nova instalação e restaura o código para o disco local de runtimes seguintes. Dependências Python continuam instaladas por runtime. Instalações existentes modificadas não são sobrescritas. Não são enviados ao GitHub imagens, pesos ou resultados.
- O JSON e o grafo foram verificados offline; o comportamento do frontend e a qualidade das imagens exigem execução real no Colab.
