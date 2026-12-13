"""**`plot_cycle_map`**: Dibuja en qué tramos de la canción aparece cada ciclo, por voz.
"""

def plot_cycle_map(groups, duration, filename='mapa_ciclos', layers=None):

    rows = len(groups) + (layers is not None)
    fig, ax = plt.subplots(figsize=(14, 1.1 + 0.95 * rows), facecolor=BG)
    ax.set_facecolor(BG)
    cmap = plt.get_cmap('tab10')
    rotulos = []

    for row, (voice, cycles) in enumerate(groups.items()):
        ax.text(-0.01 * duration, row, voice, color='white', ha='right', va='center', fontsize=15)

        for c in cycles:
            ax.add_patch(Rectangle((c.start, row - 0.36), c.end - c.start, 0.72, ec=BG, lw=1, alpha=0.45 if c.doubled >= 0.8 else 1.0,
                                   fc=cmap((ord(c.label) - 65) % 10)))
            rotulos.append((c, row))

    if layers is not None:                                                         # capas de guitarra: nivel y cambios de loop
        events, level, dt = layers
        row = len(groups)
        ax.text(-0.01 * duration, row - 0.1, 'Capas', color='white', ha='right', va='center', fontsize=15)
        ax.text(-0.01 * duration, row + 0.3, 'nivel 0-1', color='0.75', ha='right', va='center', fontsize=11)
        ax.fill_between(np.arange(len(level)) * dt, row + 0.36, row + 0.36 - 0.72 * np.clip(level, 0, 1), color='0.5', lw=0)

        x1 = 1.006 * duration                                                      # escala del nivel: 1 = percentil 95 de la guitarra
        ax.plot([x1, x1], [row + 0.36, row - 0.36], color='white', lw=1, clip_on=False)
        for v in (0, 0.5, 1):
            y = row + 0.36 - 0.72 * v
            ax.plot([x1, x1 + 0.006 * duration], [y, y], color='white', lw=1, clip_on=False)
            ax.text(x1 + 0.01 * duration, y, f'{v:g}', color='white', ha='left', va='center', fontsize=11)

        for t, kind in events:
            ax.plot(t, row - 0.45, '^' if kind == 'entra' else 'v', color='#50c878' if kind == 'entra' else '#e05050', ms=7)

    ax.set_xlim(0, duration)
    ax.set_ylim(rows - 0.5, -0.5)
    fig.canvas.draw()                                                              # rótulo dentro de su barra, sin montarse en la vecina:
    rend = fig.canvas.get_renderer()                                               # completo si cabe, solo la letra si no, nada si tampoco
    for c, row in rotulos:
        ancho = ax.transData.transform((c.end, row))[0] - ax.transData.transform((c.start, row))[0]
        for txt in (f'{c.label}  {c.period:.2f} s', c.label):
            t = ax.text((c.start + c.end) / 2, row, txt, color='white', ha='center', va='center', fontsize=11.5)
            if t.get_window_extent(rend).width <= ancho - 6:
                break
            t.remove()

    ax.set_title('Mapa temporal de ciclos y capas', loc='left', color='white', fontsize=15, pad=12)
    ax.set_xlabel('Tiempo de la canción (mm:ss)', color='white', fontsize=12)
    ax.set_yticks([])

    ax.set_xticks(np.arange(0, duration, 30))
    ax.set_xticklabels([_mmss(t) for t in np.arange(0, duration, 30)], color='white', fontsize=11)
    ax.tick_params(colors='white', length=3)

    for s in ax.spines.values():
        s.set_visible(False)

    path = OUTPUT_DIR / f'{filename}.png'
    fig.savefig(path, dpi=130, bbox_inches='tight', facecolor=BG)
    plt.close(fig)

    display(IPyImage(filename=str(path)))

    return path
