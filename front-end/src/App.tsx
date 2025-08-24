import { useEffect, useState } from 'react'
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import './App.css'

function App() {

  useEffect(() => {
    document.title = "News or Wiki";
  }, []);

  const [buffer, setBuffer] = useState("");
  const [buffer2, setBuffer2] = useState("");
  const [newsResult, setNewsResult] = useState([]);
  const [newsResult2, setNewsResult2] = useState("");
  const [newWiki, setNewWiki] = useState("")

  const setup_llm = async (content) => {
    console.log(content)
    const response = await fetch("http://127.0.0.1:5000/setup_llm", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ data: content })  
    });

    const result = await response.json();

    console.log(result)
    alert(result);
  }

  const send_question = async () => {
    console.log(buffer2)
    const response = await fetch("http://127.0.0.1:5000/ask_news", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ data: buffer2 })  
    });

    const result = await response.json();
    console.log(result.response)
    setNewsResult2(result  .response)
  }


  const sendToAPI = async () => {
    try {
      const response = await fetch("http://127.0.0.1:5000/process", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ data: buffer })  
      });

      const result = await response.json();

      console.log("API response:", result.response);
      const result_data = result.response
      if (Array.isArray(result_data)){
        setNewsResult(result_data)
        setNewWiki("")        
      } else {
        setNewsResult([])
        setNewWiki(result_data) 
      }

      alert("Sent successfully!");
    } catch (error) {
      console.error("Error sending data:", error);
      alert("Error sending data!");
    }
  };

  return (
    <>
      <div style={{ padding: "20px", fontFamily: "Arial" }}>
        <h1 className="mb-5">News or Wiki</h1>
        <input
          placeholder="News on Canada"
          value={buffer}
          onChange={(e) => setBuffer(e.target.value)}
           className="flex-grow px-4 py-2 border-gray-300 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 me-4"
        />
        <button onClick={sendToAPI} >Send to API</button>
      </div>
      <p>
        Result: 
      </p>

      {newWiki !== "" && <p  className="text-gray-800 text-base leading-relaxed mb-4">{newWiki}</p>}
      <div className="p-6 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">        
        {newsResult.map((news, index) => (
          <>
          <Card key={index} className="flex flex-col shadow-md rounded-2xl hover:shadow-lg transition">
            <CardContent className="flex flex-col flex-grow p-4">
              <h2 className="text-xl font-bold text-blue-700 mb-2">{news.title}</h2>
              <p className="text-sm text-gray-500 mb-2">Source: {news.source}</p>
              <p className="text-gray-700 mb-4">{news.description}</p>
              
              {/* Buttons side by side */}
              <div className="mt-auto gap-2 pt-4 content-center">
                <Button asChild>
                  <a href={news.url} target="_blank" rel="noopener noreferrer">
                    Read More
                  </a>
                </Button>
                <Button variant="secondary" onClick={() => setup_llm(news.content)} >
                  Chat
                </Button>
              </div>
            </CardContent>
          </Card></>
        ))}
      </div>
      
      <div className="hidden">
        <div style={{ padding: "20px", fontFamily: "Arial" }}>
          <h1>Buffer Sender For Questions</h1>
          <textarea
            rows={6}
            cols={50}
            placeholder="Type something..."
            value={buffer2}
            onChange={(e) => setBuffer2(e.target.value)}
            style={{ display: "block", marginBottom: "10px" }}
          />
          <button onClick={send_question}>Send to API</button>
        </div>
        <p>
          API Result: 
        </p>
        <p>
          {newsResult2}
        </p>        
      </div>

    </>

  );
}

export default App
