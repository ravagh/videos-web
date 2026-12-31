"""Lista de planos do vídeo. Colunas: início (s), clipe Pixabay, entrada no clipe (s), velocidade,
aproximação lenta, correção de cor, transição que ENTRA no plano."""
FPS, END, H = 30, 78.0, 12   # H = quadros de sobra em cada ponta, usados pelas transições
FLAT = "eq=contrast=1.22:saturation=1.3:brightness=0.02,"   # material sem correção de cor
SHOTS = [
 (0.00, 74888, 2, 1.25, 0, "", "-"),  # Todo grande futuro começa
 (2.00, 116105, 1, 1.2, 0, "", "zoom"),  # com a coragem de dar o primeiro passo
 (5.05, 32052, 3, 1.25, 0, "", "onda"),  # Em 2026, iniciamos uma nova jornada
 (8.95, 268230, 5.5, 1.2, 0, "", "chicote_e"),  # movida por grandes ideias
 (12.00, 71122, 2, 1.25, 1, "eq=gamma=1.35:contrast=1.08,", "chicote_c"),  # novos desafios
 (13.40, 23215, 1, 1, 0, "", "zoom"),  # e, acima de tudo
 (14.75, 225948, 2.6, 1, 1, FLAT, "chicote_d"),  # confiança no potencial
 (17.10, 154950, 1, 1, 0, "crop=1500:844:0:120,scale=1920:1080:flags=lanczos,", "zoom"),  # das pessoas que fazem parte
 (19.45, 264433, 3, 1, 0, "", "onda"),  # A Interocean nasce com grandes ambições
 (22.55, 23008, 2, 1, 0, "", "zoom"),  # nenhuma grande conquista
 (24.40, 273921, 1, 1.2, 1, FLAT, "chicote_e"),  # é construída sozinha
 (26.72, 215751, 3, 1.2, 1, "", "chicote_d"),  # Cada talento
 (28.08, 40053, 2, 1.2, 1, "", "chicote_d"),  # cada esforço
 (29.50, 269503, 5.5, 1.2, 0, "", "chicote_d"),  # cada contribuição
 (32.32, 141056, 0.6, 1.3, 0, "crop=1728:972:96:54,scale=1920:1080:flags=lanczos,", "zoom"),  # transformar nossa visão em realidade
 (35.62, 358403, 6, 1.5, 0, "", "onda"),  # 2027 será um ano de crescimento
 (38.90, 176930, 25.5, 2, 0, "", "chicote_c"),  # oportunidades
 (40.05, 42481, 3, 1, 0, "", "chicote_e"),  # superação
 (41.30, 211204, 5, 1, 0, "", "zoom"),  # grandes realizações
 (43.08, 31367, 6, 1, 1, "eq=gamma=1.15,", "chicote_e"),  # desafios pela frente
 (45.02, 29021, 10, 2, 1, "", "chicote_d"),  # oportunidade de construir
 (47.90, 23759, 10, 1, 0, "", "zoom"),  # algo extraordinário
 (49.85, 137265, 5, 1.2, 0, FLAT, "chicote_e"),  # juntos
 (51.22, 199001, 5, 3, 1, "", "onda"),  # este novo ano renove nossos sonhos
 (54.10, 46284, 1.4, 1.2, 1, "", "zoom"),  # fortaleça nossa união
 (55.90, 237249, 1, 1.2, 1, "", "luz"),  # ir cada vez mais longe
 (59.10, 198887, 0.7, 1, 1, "", "luz"),  # Obrigado por acreditarem
 (61.82, 269500, 0.5, 1.2, 0, "", "chicote_e"),  # fazerem parte do início
 (64.55, 129181, 22, 2, 1, "", "luz"),  # O futuro está à nossa frente
 (67.08, 129250, 5, 3, 1, "", "zoom"),  # vamos construí-lo juntos
 (69.62, 134017, 0.7, 1.5, 0, "", "flash"),  # Feliz 2027!
 (71.85, None, 0, 1, 0, "", "onda"),  # encerramento com a logo
]
CUTS = [round(s[0]*FPS) for s in SHOTS] + [round(END*FPS)]
