"""Render the D532 article figure from the released observation table."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

HERE = Path(__file__).resolve().parent


def main():
    with (HERE / 'observations.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    measured = [r for r in rows if r['status'] != 'UNCOLLECTED']
    missing = [int(r['ordinal']) for r in rows if r['status'] == 'UNCOLLECTED']
    loss = [r for r in measured if int(r['full'])]
    fig, ax = plt.subplots(figsize=(8, 3.9), layout='constrained')
    ax.set_yscale('log')
    for key, label, color in [('p50_ps', 'p50', '#6b7280'), ('p99_ps', 'p99', '#007a74'),
                              ('p999_ps', 'p99.9', '#245098')]:
        ax.scatter([int(r['ordinal']) for r in measured], [int(r[key]) / 1e6 for r in measured],
                   s=9, color=color, alpha=0.85, linewidths=0, label=label)
    ax.scatter([int(r['ordinal']) for r in loss], [int(r['p999_ps']) / 1e6 for r in loss],
               s=49, facecolors='none', edgecolors='#a5351e', linewidths=1.5, label='Capture with FULL')
    ax.axvspan(min(missing) - 0.5, max(missing) + 0.5, facecolor='#ededed',
               edgecolor='#777777', hatch='///', linewidth=0.4, label='Uncollected')
    ax.axvline(179.5, color='#555555', ls='--', lw=0.8)
    ticks = [0.3, 1, 3, 10, 30, 100, 300, 1000, 3000]
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f'{value:g}'))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set(xlim=(-2, 361), ylim=(0.27, 5400), xlabel='Scheduled capture ordinal',
           ylabel='Accepted-event latency (µs, log scale)', xticks=[0, 60, 120, 180, 240, 300, 359])
    for xpos, text in [(0.245, 'Block 1'), (0.735, 'Block 2')]:
        ax.text(xpos, 0.95, text, transform=ax.transAxes, ha='center', color='#404040')
    ax.set_axisbelow(True)
    ax.grid(which='major', axis='y', color='#dadada', lw=0.55)
    ax.spines[['right', 'top']].set_visible(False)
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, 1.01), ncol=5, frameon=False, fontsize=9)
    fig.savefig(HERE / 'latency-by-capture.pdf', metadata={'CreationDate': None, 'ModDate': None})
    plt.close(fig)


if __name__ == '__main__':
    main()
