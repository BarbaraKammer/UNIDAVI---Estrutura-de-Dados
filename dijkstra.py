import pandas as pd
import networkx as nx
from pyvis.network import Network
import webbrowser

def calcular_dijkstra(grafo, origem): # Definição da função de dijkstra

    distancias = {v: float('inf') for v in grafo} # Inicializa todas as distâncias como infinito
    distancias[origem] = 0 # Distância da origem para ela mesma é 0, vertice inicial
    visitados = set()
    antecessores = {v: None for v in grafo}  # guarda o caminho

    while visitados != set(distancias):
        vertice_atual = None
        menor_distancia = float('inf')
        for v in grafo:
            if v not in visitados and distancias[v] < menor_distancia:
                vertice_atual = v
                menor_distancia = distancias[v]

        if vertice_atual is None:  # grafo desconexo
            break

        visitados.add(vertice_atual)

        for vizinho, peso in grafo[vertice_atual].items():
            if distancias[vertice_atual] + peso < distancias[vizinho]:
                distancias[vizinho] = distancias[vertice_atual] + peso
                antecessores[vizinho] = vertice_atual

    return distancias, antecessores

def reconstruir_caminho(antecessores, origem, destino):
    caminho = []
    atual = destino
    while atual is not None:
        caminho.insert(0, atual)
        atual = antecessores[atual]
    if caminho[0] == origem:
        return caminho
    else:
        return None  # não há caminho

# === Ler grafo do Excel ===
arquivo = "arestas.xlsx"
df = pd.read_excel(arquivo)

grafo = {}
for _, row in df.iterrows():
    origem, destino, peso = row["Origem"].strip().upper(), row["Destino"].strip().upper(), row["Peso"]

    if origem not in grafo:
        grafo[origem] = {}
    grafo[origem][destino] = peso

    # grafo não-direcionado
    if destino not in grafo:
        grafo[destino] = {}
    grafo[destino][origem] = peso

# === Perguntar ao usuário ===
origem = input("Digite o vértice de origem: ").strip().upper()
destino = input("Digite o vértice de destino: ").strip().upper()

distancias, antecessores = calcular_dijkstra(grafo, origem)
caminho = reconstruir_caminho(antecessores, origem, destino)

if caminho:
    print(f"\nCaminho com menor custo de {origem} até {destino}: {caminho}")
    print(f"Custo total: {distancias[destino]}")
else:
    print(f"\nNão existe caminho entre {origem} e {destino}.")

# === Criar grafo NetworkX para PyVis ===
G = nx.Graph()
for u, vizinhos in grafo.items():
    for v, peso in vizinhos.items():
        G.add_edge(u, v, peso=peso)

# === Criar grafo interativo PyVis ===
net = Network(height="750px", width="100%", bgcolor="#f0f0f0", font_color="black")

# Adicionar nós
for node in G.nodes():
    net.add_node(node, label=node, color="pink", size=25)

# Adicionar arestas
for u, v, data in G.edges(data=True):
    if caminho and u in caminho and v in caminho:
        # Destaque do caminho mais curto
        idx_u, idx_v = caminho.index(u) if u in caminho else -1, caminho.index(v) if v in caminho else -1
        if abs(idx_u - idx_v) == 1:
            net.add_edge(u, v, label=str(data['peso']), color="red", width=4)
        else:
            net.add_edge(u, v, label=str(data['peso']), color="black", width=2)
    else:
        net.add_edge(u, v, label=str(data['peso']), color="black", width=2)

# Mostrar controles de física
net.show_buttons(filter_=['physics'])

# Salvar HTML
arquivo_saida = "grafo_interativo.html"
net.write_html(arquivo_saida, notebook=False)
print(f"Grafo interativo gerado: {arquivo_saida}")

# Abrir no navegador automaticamente
webbrowser.open(arquivo_saida)