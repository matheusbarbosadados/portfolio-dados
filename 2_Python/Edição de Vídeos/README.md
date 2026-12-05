###### **EDITOR DE VÍDEO**



Script que reúne, em um menu só, as principais ferramentas para editar um vídeo: cortar um trecho, girar, espelhar e comprimir para um tamanho escolhido. O resultado é sempre salvo como um arquivo novo.



###### **ARQUIVOS**



**editor_video.py** - menu principal com cortar, girar, espelhar e comprimir

**sons.py** - toca um aviso sonoro quando cada ação termina (opcional)



###### **ANTES DE USAR**



1. Instale as bibliotecas: pip install imageio-ffmpeg pygame
2. Se já tiver o FFmpeg instalado no Windows, o script usa ele automaticamente.
3. Para o aviso sonoro, deixe o sons.py na mesma pasta do editor_video.py.



###### **COMO USAR**



1. Abra o script e clique no ícone de executar.
2. No menu, escolha uma opção: 1 (editar), 2 (girar), 3 (espelhar), 4 (comprimir) ou 0 (sair).
3. Escolha o vídeo na janela que abre.
4. Siga as perguntas no terminal:
   - Editar: informe o início e o fim do corte (Enter sem escolher nada começa no início ou vai até o final) e escolha o modo, 1 (rápido) ou 2 (preciso).
   - Girar: escolha 90 graus para a direita, 90 graus para a esquerda ou 180 graus.
   - Espelhar: escolha horizontal ou vertical.
   - Comprimir: informe o tamanho desejado em MB.
5. Aguarde a mensagem de conclusão e abra o arquivo gerado.
6. Ao terminar, o menu volta e você pode fazer outra ação. Digite 0 para sair.



###### **COMO FUNCIONA**



1. Procura o FFmpeg instalado ou o que vem com o imageio-ffmpeg.
2. Abre uma janela, na pasta do script, para escolher o vídeo.
3. Editar: aceita o tempo em minutos e segundos (5:01), só em segundos (301) ou em horas, minutos e segundos (1:01:00), e confere se o fim é maior que o início.
4. No modo rápido, copia o trecho sem refazer o vídeo, sem perda de qualidade.
5. No modo preciso, refaz o vídeo e corta no ponto exato, mas demora mais.
6. Girar e espelhar: refazem o vídeo com qualidade muito próxima da original e mostram a porcentagem de andamento.
7. Comprimir: lê a duração do vídeo, calcula a taxa de bits necessária para chegar perto do tamanho escolhido e comprime em duas etapas (análise e compressão), o que mantém a melhor qualidade possível para aquele tamanho.
8. Se o tamanho pedido for pequeno demais para a duração do vídeo, avisa que a imagem ficará ruim e pergunta se deve continuar.
9. Salva o resultado na mesma pasta do vídeo, com o final "_corte", "_girado", "_espelhado" ou "_comprimido" no nome. Se o nome já existir, cria o número seguinte (2, 3 e assim por diante), sem apagar nada. O vídeo original nunca é alterado.
10. A cada ação concluída, mostra o tempo gasto e toca o aviso sonoro. Ao sair, mostra o tempo total de execução.



###### **BIBLIOTECAS**



imageio-ffmpeg, pygame (opcional), tkinter, subprocess, shutil, pathlib, collections, re, time, os



###### **LIMITAÇÕES**



- Depende do FFmpeg.
- No modo rápido do corte, o ponto de corte pode variar alguns segundos em relação ao tempo informado.
- O modo preciso é mais lento, pois refaz o vídeo.
- Corta apenas um trecho por vez.
- Girar, espelhar e comprimir salvam o resultado sempre em formato MP4.
- Comprimir sempre perde alguma qualidade, e o tamanho final fica próximo do pedido, mas não exatamente igual.
- Em vídeos muito longos, tamanhos muito pequenos deixam a imagem com pouca qualidade.
- Sem o pygame, o aviso sonoro usa um beep simples do Windows.
