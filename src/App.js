import logo from './logo.svg';
import './App.css';
import { useEffect, useState } from 'react';
import { getMessage } from './Api';
import axios from 'axios';

function App() {

  const [message, setMessage] = useState("");
  const [query, setQuery] = useState("");
  const [response, setResponse] = useState("");

  useEffect(() => {
    getMessage()
      .then((res) => {
        setMessage(res.data.message)
        console.log("Response from backend:", res);
      })
      .catch((err) => console.error(err));
  }, []);

  const askQuestion = async (query) => {
    try {
      const { data } = await axios.post("http://localhost:8000/ask", { query });
      console.log(data.answer ,"data.answer");
      setResponse(data.answer);
    } catch (error) {
      console.error(error);
    }
  };

  return (
    <div className="App">

      <h1>Frontend + Python Backend Connected ✅</h1>
      <input type="text" placeholder='Type something...' value={query} onChange={(e) => setQuery(e.target.value)} />
      <button onClick={() => askQuestion(query)}>Get Response</button>
      <p>{message}</p>
      <p>{response}</p>
    </div>

  );
}

export default App;
