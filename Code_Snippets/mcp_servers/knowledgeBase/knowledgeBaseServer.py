from asyncio.log import logger

from fastmcp import FastMCP
from rag import search
mcp = FastMCP("Knowledge Base Server")

import logging
@mcp.tool()
def search_knowledge_base(query: str):
    """Searches the Company Knowledge base: leave, medical, hr, tech_docs, rca, travel expenses. Use this knowledge for any question about the company. Return the most relevant passage with its source."""
    results = search(query, top_k=2)

    logger.info(f" Knowledge base search: {query}")
    for r in results:
        logger.info(f"    {r['score']:.2f} - {r['source']}  #{r['chunk_id']}")

    blocks = []
    for r in results:
        sourceFileName = r['source']
        chunkId = r['chunk_id']
        chunkText = r['text']

        header = f"[{sourceFileName} #{chunkId}]"
        block = f"{header}\n{chunkText}"
        blocks.append(block)
    return "\n\n".join(blocks)

mcp.run(show_banner=False)