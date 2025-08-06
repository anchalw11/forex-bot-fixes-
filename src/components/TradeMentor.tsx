import React, { useState, useEffect, useRef } from 'react';
import { useParams } from 'react-router-dom';
import io, { Socket } from 'socket.io-client';

interface Trade {
  id: string;
  symbol: string;
  entryPrice: number;
  stopLoss: number;
  takeProfit: number;
  status: string;
}

interface Message {
  id: number;
  text: string;
  timestamp: string;
  sender: 'user' | 'mentor';
}

const TradeMentor: React.FC = () => {
  const { tradeId } = useParams<{ tradeId: string }>();
  const [trade, setTrade] = useState<Trade | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [newMessage, setNewMessage] = useState('');
  const socketRef = useRef<Socket | null>(null);

  useEffect(() => {
    // Fetch trade details
    fetch(`http://localhost:3001/api/trades/${tradeId}`)
      .then(res => res.json())
      .then(data => {
        setTrade(data);
        setMessages(data.messages);
      });

    // Connect to WebSocket
    socketRef.current = io('http://localhost:3001');

    socketRef.current.emit('joinTradeRoom', tradeId);

    socketRef.current.on('newMessage', (message: Message) => {
      setMessages(prevMessages => [...prevMessages, message]);
    });

    return () => {
      socketRef.current?.disconnect();
    };
  }, [tradeId]);

  const handleSendMessage = () => {
    if (newMessage.trim() && socketRef.current) {
      socketRef.current.emit('sendMessage', { tradeId, message: newMessage });
      setNewMessage('');
    }
  };

  if (!trade) {
    return <div>Loading...</div>;
  }

  return (
    <div className="p-6 bg-gray-900 text-white min-h-screen flex flex-col">
      <h1 className="text-3xl font-bold mb-4 text-center">Trade Mentor: {trade.symbol}</h1>
      <div className="flex-grow grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="md:col-span-2 flex flex-col">
          <div className="bg-gray-800 p-4 rounded-lg shadow-lg flex-grow flex flex-col">
            <h2 className="text-xl font-semibold mb-4">Live Guidance</h2>
            <div className="flex-grow overflow-y-auto mb-4 p-4 bg-gray-700 rounded" style={{ backgroundImage: 'url(/whatsapp-bg.png)', backgroundSize: 'cover' }}>
              {messages.map((msg) => (
                <div key={msg.id} className={`flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'} mb-4`}>
                  <div className={`max-w-md p-3 rounded-lg ${msg.sender === 'user' ? 'bg-green-700 text-white' : 'bg-gray-600 text-white'}`}>
                    <p>{msg.text}</p>
                    <p className="text-xs text-gray-300 mt-1 text-right">{new Date(msg.timestamp).toLocaleTimeString()}</p>
                  </div>
                </div>
              ))}
            </div>
            <div className="flex">
              <input
                type="text"
                value={newMessage}
                onChange={(e) => setNewMessage(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
                className="flex-grow p-3 rounded-l-full bg-gray-600 text-white focus:outline-none"
                placeholder="Type your message..."
              />
              <button
                onClick={handleSendMessage}
                className="bg-green-600 hover:bg-green-700 text-white p-3 rounded-r-full"
              >
                <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 5l7 7m0 0l-7 7m7-7H3" />
                </svg>
              </button>
            </div>
          </div>
        </div>
        <div className="bg-gray-800 p-4 rounded-lg shadow-lg">
          <h2 className="text-xl font-semibold mb-4">Trade Details</h2>
          <p><strong>Status:</strong> <span className={`px-2 py-1 rounded ${trade.status === 'active' ? 'bg-green-600' : 'bg-red-600'}`}>{trade.status}</span></p>
          <p><strong>Entry Price:</strong> {trade.entryPrice}</p>
          <p><strong>Stop Loss:</strong> {trade.stopLoss}</p>
          <p><strong>Take Profit:</strong> {trade.takeProfit}</p>
        </div>
      </div>
    </div>
  );
};

export default TradeMentor;
