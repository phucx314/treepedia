import asyncio
import httpx
import json

async def main():
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Create a session
        r = await client.post('http://localhost:8000/sessions', json={"title": "Test Session"})
        session_id = r.json()['id']
        
        # Ask root question
        r = await client.post(f'http://localhost:8000/sessions/{session_id}/root-question', json={"question": "What is AI?"})
        root_node = r.json()
        
        # Create branch
        r = await client.post(f'http://localhost:8000/sessions/{session_id}/branches', json={
            "parentNodeId": root_node['id'],
            "sourceMessageId": root_node['messages'][1]['id'],
            "selectedText": "AI",
            "selectedStartOffset": 0,
            "selectedEndOffset": 2,
            "question": "What is it really?"
        })
        branch_node = r.json()
        print(f"Branch Response: {json.dumps(branch_node, indent=2)}")

        # Refetch session
        r = await client.get(f'http://localhost:8000/sessions/{session_id}')
        session = r.json()
        print("\nSession Nodes:")
        for n in session['nodes']:
            print(f"Node {n['id']} type {n['type']} has {len(n.get('messages', []))} messages")

asyncio.run(main())
