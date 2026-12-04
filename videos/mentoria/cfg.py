# Tramos que se conservan (segundos del original)
SEG=[(0.00,4.12),(4.52,7.97),(8.30,12.86),(13.34,15.95),(16.68,18.45),(18.87,20.86),(21.04,23.34),(23.82,24.42),(24.86,26.14),
     (26.48,28.04),(28.53,31.27),(31.38,34.02),(34.60,38.70),(39.40,39.60),(39.95,40.60),(40.92,42.10)]
# Ajustar cada corte al cuadro exacto (30 fps) para que voz y video no se desfasen
SEG=[(round(a*30)/30,round(b*30)/30) for a,b in SEG]
SCENES=[0,8.3,13.07,20.87,28.53,34.33]          # cambios de toma en el original
END=sum(b-a for a,b in SEG); TOT=END+3.87
def s2o(t):
    o=0
    for a,b in SEG:
        if a-0.3<=t<=b+0.05: return o+min(max(0,t-a),b-a)
        o+=b-a
    return None
def scene_out(k):  # tiempo de salida donde empieza la escena k
    o=0
    for a,b in SEG:
        if a>=SCENES[k]-0.01: return o
        o+=b-a
