from typing import Any, Dict, Generator, Optional, Tuple
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import networkx as nx
from powerlab.utils.simulation import sim

class Diagram:
    """ Render simulation connectivity as a graph. """

    def _iter_vars(self, comp: Any, internal: bool) -> Generator[Tuple[Any, str], None, None]:
        """Yield (Var, label) pairs from component attributes and internal_vars."""
        from powerlab.utils.var import Var

        # 1. Scrape Dataclass Fields
        for attr in getattr(comp, '__dataclass_fields__', {}):
            val = getattr(comp, attr, None)
            items = val if isinstance(val, (list, tuple)) else [val]
            for item in items:
                if isinstance(item, Var):
                    if not getattr(item, 'name', ''):
                        try: item.name = attr
                        except: pass
                    yield item, attr

        # 2. Scrape Internal Vars
        if internal and hasattr(comp, 'internal_vars'):
            extra = comp.internal_vars()
            try:
                if isinstance(extra, dict): yield from extra.items()
                elif isinstance(extra, (list, tuple)) and not isinstance(extra, str):
                    yield from ((v, f'int_{i}') for i, v in enumerate(extra))
                elif isinstance(extra, Var): yield extra, 'internal'
            except: pass

    def graph_data(self, show_int: bool = False) -> Dict[str, Any]:
        """Build graph nodes and edges."""
        nodes, edges, var_map = [], [], {}

        def add_comp(lst, kind, offset=0):
            for i, c in enumerate(lst, start=offset):
                nid = f"{kind}-{i}"
                nodes.append({'id': nid, 'label': c.__class__.__name__, 'kind': kind,
                              'src': getattr(c, '_is_source', False)})
                for var, attr in self._iter_vars(c, show_int):
                    vid = id(var)
                    if vid not in var_map: var_map[vid] = (var, attr)
                    edges.append({'source': f'var-{vid}', 'target': nid})

        add_comp(sim._models, 'model')
        add_comp(sim._controllers, 'controller', len(sim._models))

        for vid, (var, attr) in var_map.items():
            name = getattr(var, 'name', '') or attr or 'unnamed'
            vtype = var.__class__.__name__
            pre = {'Const': '[C]', 'Input': '[I]', 'Output': '[O]'}.get(vtype, '')
            nodes.append({'id': f'var-{vid}', 'label': f"{pre} {name}".strip(), 'kind': 'var'})

        return {'nodes': nodes, 'edges': edges}

    def draw(self, show_int: bool = False, to_file: Optional[str] = None):
        """Render the connectivity diagram."""
        data = self.graph_data(show_int)
        G = nx.DiGraph()
        G.add_nodes_from((n['id'], n) for n in data['nodes'])
        G.add_edges_from((e['source'], e['target']) for e in data['edges'])

        if not G.nodes: raise RuntimeError('No nodes to plot.')

        pos = nx.spring_layout(G, k=1.0, iterations=100, seed=42)
        fig, ax = plt.subplots(figsize=(12, 8))

        # Config: (color, shape, size)
        sty = {'model': ('#f4a261', 's', 800), 'src': ('#2ca02c', 'o', 800), 'var': ('#666666', '.', 40)}

        # Draw Edges
        for u, v in G.edges():
            ax.plot(*zip(pos[u], pos[v]), 'k-', lw=1.5, zorder=1)

        # Draw Standard Nodes
        def draw_subset(kind, cond=lambda d: True, override_style=None):
            nlist = [n for n, d in G.nodes(data=True) if d.get('kind') == kind and cond(d)]
            if not nlist: return
            c, s, z = sty[override_style or kind]
            nx.draw_networkx_nodes(G, pos, nodelist=nlist, node_shape=s, node_color=c, 
                                   edgecolors='k', ax=ax, node_size=z)
            return nlist

        draw_subset('model', lambda d: not d['src'], 'model')
        draw_subset('model', lambda d: d['src'], 'src')
        draw_subset('var') # Returns list for label positioning

        # Draw Controllers (Parallelograms)
        ctrls = [n for n, d in G.nodes(data=True) if d['kind'] == 'controller']
        dx, dy, sk = 0.08, 0.1, 0.05
        for n in ctrls:
            x, y = pos[n]
            pts = [[x+dx-sk, y-dy], [x+dx+sk, y+dy], [x-dx+sk, y+dy], [x-dx-sk, y-dy]]
            ax.add_patch(Polygon(pts, closed=True, fc='#4c78ff', ec='k', lw=1.5, zorder=3))

        # Labels
        for n, d in G.nodes(data=True):
            x, y = pos[n]
            is_var = d['kind'] == 'var'
            ax.text(x, y + (0.08 if is_var else -0.15), d.get('label', ''), fontsize=9, 
                    fontweight='normal' if is_var else 'bold', ha='center', va='center', zorder=4)

        ax.set_axis_off()
        plt.tight_layout()
        if to_file: plt.savefig(to_file, bbox_inches='tight', dpi=150)
