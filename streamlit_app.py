import streamlit as st
import json
from graphkit import DAG, InMemoryStore, RedisStore
from sample.sample_graph import MarketDataNode, CarrySignalPrimary, CarrySignalSecondary, ReconcileNode, PublisherNode

st.set_page_config(page_title="Graph Monitor", layout="wide")
st.title("Graph Monitor (Demo)")

use_redis = st.sidebar.checkbox("Use Redis store", value=False)
if use_redis:
    store = RedisStore()
else:
    store = InMemoryStore()

md = MarketDataNode("md_EURUSD", "EURUSD")
p1 = CarrySignalPrimary("carry_primary", md)
p2 = CarrySignalSecondary("carry_secondary", md)
rc = ReconcileNode("carry_recon", p1, p2)
pub = PublisherNode("publisher", rc)

dag = DAG([md])

st.subheader("Topology")
st.graphviz_chart("digraph G { md_EURUSD -> carry_primary; md_EURUSD -> carry_secondary; carry_primary -> carry_recon; carry_secondary -> carry_recon; carry_recon -> publisher; }")

st.subheader("Node States")
cols = st.columns(3)
i = 0
for n in dag.all_nodes:
    with cols[i % 3]:
        val = store.get(f"graph:node:{n.name}")
        st.markdown(f"**{n.name}**")
        st.code(json.dumps(val, indent=2))
    i += 1

st.info("Run: `python -m sample.run_local` in another terminal. Toggle Redis to use docker-compose Redis store with your own producer.")
