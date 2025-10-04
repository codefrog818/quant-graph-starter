import asyncio
from graphkit import DAG, Orchestrator, InMemoryStore
from sample.sample_graph import MarketDataNode, CarrySignalPrimary, CarrySignalSecondary, ReconcileNode, PublisherNode

async def main():
    store = InMemoryStore()

    md = MarketDataNode("md_EURUSD", "EURUSD")
    p1 = CarrySignalPrimary("carry_primary", md)
    p2 = CarrySignalSecondary("carry_secondary", md)
    rc = ReconcileNode("carry_recon", p1, p2)
    pub = PublisherNode("publisher", rc)

    dag = DAG([md])
    orch = Orchestrator(dag, store, process_workers=2)

    for _ in range(50):
        await orch.incremental([md])
        await asyncio.sleep(0.2)

    await orch.close()

if __name__ == "__main__":
    asyncio.run(main())
