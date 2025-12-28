
const http = require('http');


const server = http.createServer((req, res) => {
    
    
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
    if (req.method === 'OPTIONS') {
        res.writeHead(204);
        res.end();
        return;
    }

    if (req.url === '/api/goals') {
        res.writeHead(200, { 'Content-Type': 'application/json' });
        const goals = [
            { id: 1, text: "Finish Prompt Engineering Course", category: "Prompt Engineering" },
            { id: 2, text: "FastApi as a server", category: "FastApi" },
            { id: 3, text: "Chatbot using Langchain", category: "Langchain" }
        ];
        res.end(JSON.stringify(goals));
    } else if (req.url === '/api/message') {
        
        res.writeHead(200, { 'Content-Type': 'application/json' });
        
        
        const myMessage = { message: 'Heyy arwa and tala :) !' };
        
        
        res.end(JSON.stringify(myMessage));
        
    } else {
       
        res.writeHead(404, { 'Content-Type': 'text/plain' });
        res.end('Not Found');
    }
});

const PORT = 3001;
server.listen(PORT, () => {
    console.log('------------------------------------------------');
    console.log('Server is running!');
    console.log('Go to your HTML file and click the button.');
    console.log('------------------------------------------------');
});
