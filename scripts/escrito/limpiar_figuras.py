"""Versiones de las figuras del escrito sin títulos, subtítulos ni notas, con una clave breve de colores y símbolos
 y el fondo claro llevado al blanco de la página.

Dentro de cada figura quedan los ejes, las marcas, lo visual y la clave de sus colores y símbolos; títulos, notas y
explicaciones pasan a las leyendas del documento (docs/escrito/capitulos/*.tex). A las figuras que usan colores o
símbolos sin clave se les añade una debajo (o encima), dibujada con matplotlib con la letra de las figuras. Lee las imágenes de
presentacion/img/ y docs/escrito/figuras/ y escribe docs/escrito/figuras/limpias/, que el escrito usa primero.
Uso: python scripts/escrito/limpiar_figuras.py [nombre.png ...]   (sin argumentos, todas)
"""
import os,sys,numpy as np
from PIL import Image
OUT="docs/escrito/figuras/limpias"; os.makedirs(OUT,exist_ok=True)
def path(n):
    for d in ("docs/escrito/figuras","presentacion/img"):   # primero las versiones del escrito (letra para 16 cm)
        if os.path.exists(f"{d}/{n}"): return f"{d}/{n}"
def bgcol(a): return np.median(np.concatenate([a[0],a[-1],a[:,0],a[:,-1]]),axis=0).astype(int)
def inkmask(a,bg): return (np.abs(a.astype(int)-bg).sum(2)>40)
def bands(a,gap=None):
    gap=gap or max(8,a.shape[0]//150)
    m=inkmask(a,bgcol(a)).any(1); out=[];s=None;last=-10**9
    for y,v in enumerate(m):
        if v:
            if s is None: s=y
            elif y-last>gap: out.append((s,last)); s=y
            last=y
    if s is not None: out.append((s,last))
    return out
def blanquear(a):
    """Lleva el fondo claro de la figura (#fcfcfb de estilo_figuras) al blanco de la página: cada canal se escala
    para que el fondo dé 255, así que los bordes suavizados y los demás colores casi no cambian. Las figuras de fondo
    oscuro (tabroll, mapas de ciclos) se dejan como están."""
    bg=bgcol(a)
    if bg.min()<235 or (bg==255).all(): return a
    return np.clip(a.astype(float)*255.0/bg,0,255).round().astype(np.uint8)
def autocrop(a,pad=24):
    m=inkmask(a,bgcol(a)); ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    return a[max(ys[0]-pad,0):ys[-1]+pad+1, max(xs[0]-pad,0):xs[-1]+pad+1]
TEXTO_PT=455.24   # ancho del texto del escrito, en puntos
ROTULO_PT=7       # letra de los nombres de las filas y de la función del acorde en el tabroll impreso
def _tira(fig,bg):
    import io
    buf=io.BytesIO(); fig.savefig(buf,format="png",dpi=100,facecolor=bg,bbox_inches="tight",pad_inches=0.04)
    import matplotlib.pyplot as plt; plt.close(fig); buf.seek(0)
    return np.array(Image.open(buf).convert("RGB"))
def _clave(W,bg,items,ancho,pt,ncol,titulo,oscuro):
    """Leyenda de una fila (o varias) con el ancho de la figura W y letra de `pt` puntos en el escrito."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D; from matplotlib.patches import Patch
    k=W/(ancho*TEXTO_PT)*72/100          # puntos de la figura auxiliar por punto impreso
    tinta="#e8e8e8" if oscuro else "#0b0b0b"; bgh="#%02x%02x%02x"%tuple(bg)
    hs,ls=[],[]
    for it in items:
        t,c,lab=it[0],it[1],it[-1]; o=it[2] if len(it)>3 else {}
        if t=="barra": h=Patch(facecolor=c,edgecolor=o.get("borde",c),hatch=o.get("hatch"),lw=0.6*k)
        elif t=="linea": h=Line2D([0],[0],color=c,lw=o.get("lw",1.6)*k,ls=o.get("ls","-"))
        else:   # punto: marcador (lleno, aro o glifo)
            h=Line2D([0],[0],ls="",marker=o.get("m","o"),ms=o.get("ms",5.5)*k,color=c,mfc=o.get("mfc",c),
                     mec=o.get("mec",c),mew=o.get("mew",1.0)*k)
        hs.append(h); ls.append(lab)
    n=ncol or len(items)
    while True:
        fig=plt.figure(figsize=(W/100,0.4)); fig.patch.set_facecolor(bgh)
        lg=fig.legend(hs,ls,loc="center",ncol=n,frameon=False,fontsize=pt*k,title=titulo,title_fontsize=pt*k,
                      handlelength=1.5,handleheight=0.9,columnspacing=1.6,handletextpad=0.5,borderaxespad=0)
        for tx in lg.get_texts(): tx.set_color(tinta)
        if titulo: lg.get_title().set_color(tinta)
        a=_tira(fig,bgh)
        if a.shape[1]<=0.98*W or n==1: return a
        n-=1
def _barra(W,bg,colores,vmin,vmax,ticks,etiquetas,rotulo,ancho,pt):
    """Barra de color horizontal, con marcas y rótulo, para un mapa de calor."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, Normalize; from matplotlib.cm import ScalarMappable
    k=W/(ancho*TEXTO_PT)*72/100; bgh="#%02x%02x%02x"%tuple(bg)
    fig=plt.figure(figsize=(W/100,1.0)); fig.patch.set_facecolor(bgh)
    alto=1.1*pt*k/72                      # alto de la barra, en fracción de la figura auxiliar (1 pulgada)
    ax=fig.add_axes([0.5-0.5*min(0.6,0.36/ancho),0.5,min(0.6,0.36/ancho),alto])
    cb=fig.colorbar(ScalarMappable(norm=Normalize(vmin,vmax),cmap=LinearSegmentedColormap.from_list("c",colores)),cax=ax,orientation="horizontal")
    cb.set_ticks(ticks); cb.set_ticklabels(etiquetas); cb.outline.set_linewidth(0.4*k)
    ax.tick_params(labelsize=pt*k,colors="#0b0b0b",width=0.5*k,length=2.5*k)
    ax.set_title(rotulo,fontsize=pt*k,color="#0b0b0b",pad=3*k)   # rótulo encima: no se sale por los lados
    return _tira(fig,bgh)
def con_clave(a,claves):
    """Pega las claves (leyendas o barras de color) debajo de la figura, o encima si piden arriba=True."""
    bg=bgcol(a); W=a.shape[1]
    for c in claves:
        c=dict(c); arriba=c.pop("arriba",False); ancho=c.pop("ancho",1.0); pt=c.pop("pt",7.5)
        if "barra" in c: t=_barra(W,bg,*c["barra"],ancho=ancho,pt=pt)
        else: t=_clave(W,bg,c["items"],ancho,pt,c.get("ncol"),c.get("titulo"),c.get("oscuro",False))
        t=autocrop(t,pad=4)
        if t.shape[1]>W: print(f"  aviso: la clave ({t.shape[1]} px) no cabe en el ancho de la figura ({W} px)"); t=t[:,:W]
        x0=(W-t.shape[1])//2; tira=np.empty((t.shape[0],W,3),np.uint8); tira[:]=bg; tira[:,x0:x0+t.shape[1]]=t
        sep=np.empty((max(10,W//120),W,3),np.uint8); sep[:]=bg
        a=np.concatenate([tira,sep,a] if arriba else [a,sep,tira])
    return autocrop(a)
def ventana(a, margen=2, fila=15):
    """Recorta una página del tabroll a las filas con notas, para que se imprima más grande: deja el encabezado de
    pulsos, los tramos de filas con notas (con `margen` filas a cada lado) y la franja de acordes. Los tramos vacíos
    largos entre registros (entre el bajo y la voz aguda, por ejemplo) se quitan, y una raya discontinua marca cada
    corte. Devuelve también la y de origen de cada renglón de píxeles (−1 en los cortes y en la franja de acordes), para rehacer los rótulos."""
    H,W=a.shape[:2]; b=a.astype(int); mx=b.max(2); viva=(mx>130)&(mx-b.min(2)>70)   # notas, anillos y barras
    x0=int(0.09*W); cuenta=viva[:,x0:].sum(1)
    larga=np.where(cuenta>0.55*(W-x0))[0]; larga=larga[larga>H-220]   # solo abajo: una nota pedal larga no es la franja
    franja=larga.min() if len(larga) else H+8           # barra superior de la franja (los patrones de ciclo no la tienen)
    enc=np.where(cuenta[:H//4]>0.12*(W-x0))[0].min()+48                          # fin del encabezado de pulsos
    ys=np.where(cuenta[enc:franja-6]>10)[0]+enc
    tramos=[[ys[0],ys[0]]]
    for y in ys[1:]:
        if y-tramos[-1][1]>(2*margen+6)*fila: tramos.append([y,y])
        else: tramos[-1][1]=y
    fondo=np.median(a[enc:franja,:x0//3].reshape(-1,3),0).astype(np.uint8)
    rotulos=(mx[:,:x0]>45).any(1)                       # filas de píxeles con letra en la columna de rótulos
    def libre(y,paso):                                   # corte en el hueco entre dos rótulos, nunca sobre una letra
        for d in range(0,2*fila):
            yy=y+paso*d
            if 2<=yy<H-2 and not rotulos[yy-2:yy+3].any(): return yy   # en medio de un hueco de 5 píxeles
        return y
    cab=a[:enc].copy()
    if libre(max(enc,tramos[0][0]-margen*fila),1)>enc:   # la ventana no empieza arriba: sin restos de rótulos encima
        cab[-fila:,:x0]=np.median(a[:enc,:x0//3].reshape(-1,3),0).astype(np.uint8)
    partes=[cab]; ys0=[np.arange(enc)]
    for i,(t0,t1) in enumerate(tramos):
        if i:
            c=np.empty((10,W,3),np.uint8); c[:]=fondo
            for x in range(0,W,14): c[4:6,x:x+7]=(150,150,150)
            partes.append(c); ys0.append(np.full(10,-1))
        u,v=libre(max(enc,t0-margen*fila),1),libre(min(franja-8,t1+margen*fila),-1)
        partes.append(a[u:v]); ys0.append(np.arange(u,v))
    return np.concatenate(partes+[a[franja-8:]]),np.concatenate(ys0+[np.full(H-franja+8,-1)])
CROMATICA=["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"]
def _letra(px,negrita=False):
    import matplotlib; from PIL import ImageFont
    return ImageFont.truetype(f"{matplotlib.get_data_path()}/fonts/ttf/DejaVuSans{'-Bold' if negrita else ''}.ttf",px)
def agrandar_funcion(a,px):
    """Agranda a `px` píxeles de letra la función del acorde («D modal») en la franja de una página del tabroll, que en el
    cuaderno mide 11 puntos como mucho. Abre para ello unas filas entre el cifrado y la función."""
    H,W=a.shape[:2]; b=a.astype(int); viva=(b.max(2)-b.min(2)>70); x0=int(0.09*W)
    filas=np.where(viva[:,x0:].sum(1)>0.55*(W-x0))[0]; filas=filas[filas>H-220]
    if not len(filas): return a
    y0=filas.min(); barra=viva[y0+4]                        # barra de color de arriba: una por compás
    bordes=np.flatnonzero(np.diff(np.r_[0,barra.astype(int),0])); extra=9
    a=np.concatenate([a[:y0+42],np.repeat(a[y0+41:y0+42],extra,0),a[y0+42:]])
    for x1,x2 in zip(bordes[::2],bordes[1::2]):
        if x2-x1<30: continue
        x1+=4; x2-=4; banda=a[y0+42+extra:y0+59+extra,x1:x2]; fondo=np.median(banda.reshape(-1,3),0)
        m=np.abs(banda.astype(int)-fondo).sum(2)>60; m[-1:]=False      # la última fila toca la barra de abajo
        ys,xs=np.where(m.any(1))[0],np.where(m.any(0))[0]
        if not len(xs): continue
        trozo=banda[max(ys[0]-1,0):ys[-1]+2,max(xs[0]-1,0):xs[-1]+2].copy()
        esc=min(max(px*0.75/(ys[-1]-ys[0]+1),1.0),1.6,(x2-x1-4)/trozo.shape[1])
        g=np.array(Image.fromarray(trozo).resize((round(trozo.shape[1]*esc),round(trozo.shape[0]*esc)),Image.LANCZOS))
        banda[:-1]=fondo.astype(np.uint8)
        cx=x1+(xs[0]+xs[-1])//2; base=y0+42+extra+ys[-1]+2; gx=min(max(cx-g.shape[1]//2,x1),x2-g.shape[1])
        a[base-g.shape[0]:base,gx:gx+g.shape[1]]=g
    return a
def rotular(a,orig,ys0,tonica,px,fila=15,x_rejilla=104):
    """Rehace los nombres de las filas de una página del tabroll con letra de `px` píxeles, que en una sola columna no cabe
    (las filas están a 15): grado en su color, nota regular en blanco y, en otra columna, la nota con «+» en azul."""
    from PIL import ImageDraw
    b=orig.astype(int); W=orig.shape[1]; fondo=np.median(orig[200:400,:20].reshape(-1,3),0).astype(int)
    col=b[:,W//2]; gris=[y for y in range(len(b)) if col[y].sum()>250 and np.ptp(col[y])<12]
    lineas=[y for y in gris if any(abs(y-z)==24*fila for z in gris)]; y_t=lineas[0]-fila//2-1      # centro de una fila de tónica
    donde={int(y):i for i,y in enumerate(ys0) if y>=0}; tono0=CROMATICA.index(tonica)
    filas=[]
    for k in range(-24*8,24*8):
        y=y_t-k*fila
        if not 6<=y<len(b)-7 or y not in donde: continue
        if np.abs(np.median(b[y-3:y+4,x_rejilla+4:x_rejilla+60].reshape(-1,3),0)-fondo).sum()<9: continue   # fuera de la rejilla
        g=b[y-6:y+7,20:46].reshape(-1,3); s=np.ptp(g,1); filas.append((k,donde[y],tuple(g[s.argmax()]) if s.max()>60 else None))
    chica,gruesa=_letra(px),_letra(px,True); dib=ImageDraw.Draw(Image.new("RGB",(9,9)))
    an=[max(dib.textlength(n+"+",font=chica) for n in CROMATICA),max(dib.textlength(n,font=chica) for n in CROMATICA),dib.textlength("7",font=gruesa)]
    sep=int(0.45*px); margen=int(sum(an)+3*sep+6)
    im=Image.new("RGB",(margen,a.shape[0]),tuple(int(v) for v in fondo)); d=ImageDraw.Draw(im)
    grados=sorted({k%24 for k,_,c in filas if c})
    for k,y,c in filas:
        nombre=CROMATICA[(tono0+(k%24)//2)%12]
        if k%2: d.text((margen-sep-an[0],y),nombre+"+",font=chica,fill="#6aa9ff",anchor="lm")
        else: d.text((margen-2*sep-an[0]-an[1],y),nombre,font=chica,fill="#f2f2f2",anchor="lm")
        if c: d.text((4,y),str(grados.index(k%24)+1),font=gruesa,fill=c,anchor="lm")
    return np.concatenate([np.array(im),a[:,x_rejilla:]],1)
def proc(n, drop=(), drop_last=0, rects=(), xmax=None, xmin=None, top_lines=0, gap=None, keep_crop=True, claves=(), tabroll=False, tonica=None, ancho=1.0):
    a=np.array(Image.open(path(n)).convert("RGB"))
    if tabroll:
        px=round(ROTULO_PT*(a.shape[1]+40)/(ancho*TEXTO_PT)) if tonica else 0   # letra de los rótulos, en píxeles
        if tonica: a=agrandar_funcion(a,px)
        pagina=a; a,ys0=ventana(a)
        if tonica: a=rotular(a,pagina,ys0,tonica,px)
    bg=bgcol(a); H,W=a.shape[:2]
    b=bands(a,gap)
    dl=[b[i] for i in drop]+(b[-drop_last:] if drop_last else [])
    for r in rects:   # fracciones (x0,y0,x1,y1) o píxeles si >1
        x0,y0,x1,y1=[int(v*(W if i%2==0 else H)) if v<=1 else int(v) for i,v in enumerate(r)]
        a[y0:y1,x0:x1]=bg
    if top_lines:     # quita las primeras líneas de texto con rejilla fina
        fb=bands(a,6); dl+=fb[:top_lines]
    keep=np.ones(H,bool)
    for y0,y1 in dl: keep[y0:y1+1]=False
    a=a[keep]
    if xmax: a=a[:, : int(xmax*W) if xmax<=1 else int(xmax)]
    if xmin: a=a[:, int(xmin*W) if xmin<=1 else int(xmin):]
    if keep_crop: a=autocrop(a)
    if claves: a=con_clave(a.astype(np.uint8),claves)
    Image.fromarray(blanquear(a.astype(np.uint8))).save(f"{OUT}/{n}")
    return a.shape
def tarjeta(n):
    a=np.array(Image.open(path(n)).convert("RGB")); H,W=a.shape[:2]
    card=a[H//2,W//2].astype(int)  # fondo de la tarjeta
    m=(np.abs(a[:, int(W*.1):int(W*.9)].astype(int)-card).sum(2)>60).any(1)
    # filas de texto dentro de la tarjeta (entre y=40 y H-40)
    rows=[];s=None;last=-99
    for y in range(40,H-40):
        if m[y]:
            if s is None: s=y
            elif y-last>8: rows.append((s,last)); s=y
            last=y
    rows.append((s,last))
    # primera fila = encabezado; dos últimas = pie
    keep=np.ones(H,bool)
    keep[rows[0][0]-6:rows[2][0]-30]=False      # encabezado y su raya
    keep[rows[-2][0]-6:rows[-1][1]+8]=False     # pie
    out=autocrop(a[keep])
    Image.fromarray(blanquear(out)).save(f"{OUT}/{n}"); return rows[0],rows[-2:]
SONGS=["mata_zyklek","fabienk","sarniezz","yor_zarad","utzp","angor"]
# colores de las figuras (estilo_figuras.py, figuras_album.py, render.py)
AZ,NA,VE,OC,VI,RO,GR,GOLD,GRIS="#2a78d6","#eb6834","#1baf7a","#eda100","#8b5fbf","#d1495b","#c9c8c2","#e0a03a","#52514e"
def P(c,lab,**o): return ("punto",c,o,lab)
def B(c,lab,**o): return ("barra",c,o,lab)
def L(c,lab,**o): return ("linea",c,o,lab)
GLIFO=dict(ms=7.5,mew=0)
SIMBOLOS=[P(GRIS,"Angine de Poitrine",m="$★$",**GLIFO),P(GRIS,"Primus",m="$◆$",**GLIFO),P(GRIS,"repertorio comparado",m="$▲$",**GLIFO)]
ANILLOS=[P(GOLD,"columna principal del compás",mfc="none",mew=1.4),P("#f2f2f2","otra columna de pulso",mfc="none",mew=0.8)]
PERCENTIL=(["#f1f0ea","#a9c8ef","#2a78d6","#0d3c78"],0,60,[0,15,30,45,60],["0","15","30","45","≥ 60"],"Percentil (50 = típica)")
JS=(["#0d3c78","#2a78d6","#a9c8ef","#f1f0ea"],0,0.8,[0,.2,.4,.6,.8],["0","0.2","0.4","0.6","≥ 0.8"],"Divergencia de Jensen-Shannon (0 = iguales)")
spec={
 "formula_js.png":dict(drop=[0],claves=[dict(items=[B("#06784f","My Name Is Mud"),B(GR,"centro del rock")],ancho=0.427,pt=7.5,arriba=True)]),   # leyenda redibujada con el título correcto
 "formula_percentil.png":dict(),   # su leyenda (colores) se queda
 "formula_campos.png":dict(claves=[dict(items=[P(OC,"campo regular"),P(AZ,"campo de ¼ de tono")],ancho=0.369,pt=7.5)]),
 "acierto_herramienta.png":dict(),
 "1a_armonia_matriz_verosimilitud.png":dict(drop=[0],claves=[dict(barra=PERCENTIL)]),
 "1b_armonia_mapa_fundamentales.png":dict(drop=[0]),   # título; la leyenda se queda
 "2a_melodia_uso_cuartos_de_tono.png":dict(claves=[dict(items=[B(NA,"como grado (estructural)"),B("#f5b48f","como inflexión (adorno)")],ancho=0.9,arriba=True)]),
 "2b_melodia_circulo_24edo.png":dict(claves=[dict(pt=7,items=[P(OC,"campo regular"),P(AZ,"campo de ¼ de tono"),L("#8a8984","paso dentro de un campo"),L(AZ,"paso entre campos")])]),   # figuras_album --escrito: sin título
 "3a_sintesis_ciclos_metricos.png":dict(drop=[0]),   # título
 "3c_sintesis_corpus_por_bloque.png":dict(drop=[0,1],claves=[dict(pt=6.5,items=[B("#e87ba4","radif"),B(AZ,"rock"),B(GR,"sin vecino (percentil < 5)")],ancho=0.85)]),
 "g_campos_tiempo.png":dict(),   # --escrito: sin título; la barra de color se queda (escala de la franja)
 "g_campos_resumen.png":dict(claves=[dict(items=[P(AZ,"Angine de Poitrine"),P(VE,"repertorios comparados"),P(NA,"Primus (control)"),
     P(GRIS,"no significativo",mfc="none"),B("#faece6","rango de Primus")])]),
 "g_ciclos_metricos.png":dict(drop=[0,1,13], gap=24),   # título, subtítulo y nota; la clave de artistas se queda
 "g_radar_ritmico.png":dict(claves=[dict(pt=7,items=[L(AZ,"Angine de Poitrine"),L(AZ,"Fabienk",ls="--"),L(NA,"Primus"),L(VE,"King Gizzard"),
     L(OC,"Frank Zappa"),L(VI,"King Crimson"),L(RO,"Gentle Giant")],ncol=4,ancho=0.7)]),
 "bucle_compas.png":dict(),     # --escrito: la clave de colores va en el hueco de la cuadrícula
 "g_clasificacion_detalle.png":dict(drop=[0],claves=[dict(pt=7,items=[B("#9ec5f4","corpus de menos de 100 piezas (*): fuera del veredicto",hatch="///",borde="#ffffff")])]),   # título; la barra de color (escala del percentil) se queda
 "g_equivalencias_edo.png":dict(),   # equivalencias_edo.py --escrito
 "g_matriz_rock_pop.png":dict(drop=[0,1],claves=[dict(barra=PERCENTIL,ancho=0.6)]),   # título en dos líneas
 "g_perfil.png":dict(claves=[dict(items=[P(GRIS,"una canción",ms=3.5),P(GRIS,"mediana del grupo",m="|",ms=10,mew=1.6)],ancho=0.85)]),
 "g_tarjetas_1.png":dict(drop=[0,1],drop_last=1),   # título y subtítulo; nota. La clave de colores se queda
 "g_tarjetas_2.png":dict(drop=[0,1],drop_last=1),
 "g_verosimilitud_matriz.png":dict(drop=[0,1],drop_last=1,claves=[dict(pt=7,barra=PERCENTIL)]),
 "g_verosimilitud_mapa.png":dict(drop=[0,1],drop_last=1),   # título, subtítulo y nota; la leyenda se queda
 "g_distancias_estilos_a.png":dict(),   # pruebas_de_estilo.py --escrito: dos mitades completas (eje y clave en cada una)
 "g_distancias_estilos_b.png":dict(),
 "g_veredictos_estilos_1.png":dict(),   # --escrito: una cifra por casilla
 "g_veredictos_estilos_2.png":dict(),   # la clave de colores se queda
 "g_microtonal_uso_a.png":dict(),   # microtonal.py --escrito: dos mitades completas
 "g_microtonal_uso_b.png":dict(),
 "g_microtonal_escalas_1.png":dict(drop=[0],claves=[dict(pt=6.5,items=[B(AZ,"grado regular"),B(NA,"cuarto de tono"),P("#b9b8b2","anillos: 5 % y 25 % del tiempo",mfc="none",ms=7)],ancho=0.83,arriba=True)]),   # título y subtítulo (la clave diminuta se redibuja)
 "g_microtonal_escalas_2.png":dict(claves=[dict(pt=6.5,items=[B(AZ,"grado regular"),B(NA,"cuarto de tono"),P("#b9b8b2","anillos: 5 % y 25 % del tiempo",mfc="none",ms=7)],arriba=True)]),
 "g_bloques.png":dict(claves=[dict(pt=7,items=SIMBOLOS+[P(GRIS,"corpus de menos de 100 piezas",m="$*$",**GLIFO),P(GRIS,"sin datos",m="$—$",**GLIFO)])]),
 "g_bloques_sintesis.png":dict(claves=[dict(pt=6.5,items=SIMBOLOS)]),   # --escrito; la clave de colores se queda
 "hooktheory_riff_fabienk.png":dict(claves=[dict(pt=7,items=[L(GRIS,"nota regular"),L(AZ,"nota en cuarto de tono")])]),   # hooktheory_fabienk.py
 "g_ciclo_aguda_mata.png":dict(tabroll=True),   # patrones de ciclo: solo las filas con notas
 "g_ciclo_grave_mata.png":dict(tabroll=True),
 "tabroll_fabienk.png":dict(claves=[dict(pt=7,items=ANILLOS,oscuro=True)]),
 "g_tabroll_armonia_sarniezz.png":dict(tabroll=True,tonica="E",claves=[dict(pt=7,items=ANILLOS,oscuro=True)]),
}
for g in ("kg","kc"): spec[f"g_comparar_{g}.png"]=dict(claves=[dict(barra=JS,ancho=0.95,pt=7)])   # comparar_repertorio.py --escrito: sin título ni nota
for g in ("zappa","gg"): spec[f"g_comparar_{g}.png"]=dict(drop_last=2,claves=[dict(barra=JS,ancho=0.95,pt=7)])   # su barra se cambia por la común, con rótulo
for s in ["mata_zyklek","fabienk","sarniezz","yor_zarad","utzp"]: spec[f"{s}_radar_estilos.png"]=dict(drop=[0,1,5])
ANCHO_TABROLL={"mata_zyklek":0.82}   # fracción del ancho del texto a la que se imprime cada tabroll (si el alto lo limita)
TONICA=dict(mata_zyklek="G",yor_zarad="G",angor="G",fabienk="E",sarniezz="E",utzp="E")
for s in SONGS:
    spec[f"{s}_tira_de_ciclos.png"]=dict(drop=[0,1])
    spec[f"{s}_circulo_armonico.png"]=dict(drop=[0],drop_last=1,claves=[dict(items=[B(AZ,"fundamental"),B(NA,"bajo"),L(GRIS,"cambio de fundamental")],ancho=0.48,pt=7)])   # título y pie; las barras de escala se quedan
    spec[f"{s}_mapa_ciclos.png"]=dict(drop=[0],claves=[dict(items=[P("#50c878","entra una capa",m="^"),P("#e05050","sale una capa",m="v")],oscuro=True,pt=7)])   # el título va en la leyenda
    spec[f"{s}_tabroll24.png"]=dict(tabroll=True,tonica=TONICA[s],ancho=ANCHO_TABROLL.get(s,1.0),claves=[dict(items=ANILLOS,oscuro=True,pt=7,ancho=ANCHO_TABROLL.get(s,1.0))])
only=sys.argv[1:]
for n,kw in spec.items():
    if only and n not in only: continue
    print(n, proc(n,**kw))
for s in SONGS:
    if not only or f"{s}_tarjeta.png" in only: print(s, tarjeta(f"{s}_tarjeta.png"))

def partir(n):
    """Parte una figura alta en dos mitades (…_a, …_b) por el hueco entre filas más cercano a la mitad,
    para ponerlas lado a lado en el escrito."""
    a=np.array(Image.open(f"{OUT}/{n}").convert("RGB")); H,W=a.shape[:2]
    ink=inkmask(a,bgcol(a))
    fijas=ink[H//3:2*H//3].mean(0)>0.9      # rejilla y franjas verticales: se ignoran
    m=ink[:,~fijas].any(1)
    # tramos en blanco; se corta en el centro de uno de los más largos (entre grupos, no dentro de un grupo)
    tramos=[];s=None
    for y in range(H//3,2*H//3):
        if not m[y] and s is None: s=y
        if m[y] and s is not None: tramos.append((s,y)); s=None
    largo=max(b-a for a,b in tramos)
    y=min(((a+b)//2 for a,b in tramos if b-a>=0.8*largo),key=lambda v:abs(v-H//2))
    base=n[:-4]
    for suf,parte in (("a",a[:y]),("b",a[y:])):
        Image.fromarray(autocrop(parte).astype(np.uint8)).save(f"{OUT}/{base}_{suf}.png")
    return y
for n in ():   # las figuras largas ya salen partidas de sus scripts (--escrito), cada mitad con su eje y su clave
    if not only or n in only: print(n,"partida en y =",partir(n))
