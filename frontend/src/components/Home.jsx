import React, { useState } from 'react';

const Home = () => {
  const [command, setCommand] = useState('');
  const [history, setHistory] = useState([]);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(false);
  const promptPrefix = 'search for furniture>';

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!command.trim()) return;

    setLoading(true);
    setHistory([...history, `${promptPrefix} ${command}`]);

    try {
      const res = await fetch('http://localhost:8000/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          query: command,
          top_k: 6
        })
      });

      if (!res.ok) {
        const errorData = await res.json();
        throw new Error(errorData.detail || 'Failed to fetch recommendations');
      }

      const data = await res.json();
      console.log('Response:', data); // Debug log

      setHistory(prev => [...prev, `AI> ${data.result}`]);
      setProducts(data.products || []); // Handle missing products

    } catch (err) {
      console.error('Error:', err);
      setHistory(prev => [...prev, `AI> Error: ${err.message}`]);
      setProducts([]);
    } finally {
      setLoading(false);
    }

    setCommand('');
  };

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '100vh',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        fontFamily: 'Arial, sans-serif',
        padding: '20px'
      }}
    >
      <h1 style={{ color: '#fff', marginBottom: '30px', textAlign: 'center', textShadow: '2px 2px 4px rgba(0,0,0,0.3)' }}>
        Furniture Recommendation
      </h1>

      <form
        onSubmit={handleSubmit}
        style={{
          display: 'flex',
          width: '600px',
          maxWidth: '90%',
          justifyContent: 'center',
          alignItems: 'center',
          marginBottom: '20px'
        }}
      >
        <span
          style={{
            padding: '12px 16px',
            background: '#2b7a78',
            color: '#fff',
            borderTopLeftRadius: '8px',
            borderBottomLeftRadius: '8px',
            fontWeight: 'bold',
            whiteSpace: 'nowrap'
          }}
        >
          {promptPrefix}
        </span>
        <input
          type="text"
          value={command}
          onChange={(e) => setCommand(e.target.value)}
          disabled={loading}
          style={{
            flex: 1,
            padding: '12px',
            border: '1px solid #ccc',
            borderLeft: 'none',
            outline: 'none',
            fontSize: '16px'
          }}
          placeholder="Type here... (e.g., modern sofa, wooden chair)"
        />
        <button
          type="submit"
          disabled={loading}
          style={{
            padding: '12px 24px',
            backgroundColor: loading ? '#6c757d' : '#2b7a78',
            color: '#fff',
            border: 'none',
            borderTopRightRadius: '8px',
            borderBottomRightRadius: '8px',
            cursor: loading ? 'not-allowed' : 'pointer',
            fontWeight: 'bold',
            fontSize: '16px'
          }}
        >
          {loading ? 'Searching...' : 'Enter'}
        </button>
      </form>

      {/* Chat History */}
      <div
        style={{
          width: '600px',
          maxWidth: '90%',
          minHeight: '150px',
          maxHeight: '300px',
          background: '#fff',
          borderRadius: '12px',
          boxShadow: '0 4px 20px rgba(0,0,0,0.2)',
          padding: '20px',
          marginBottom: '20px',
          overflowY: 'auto'
        }}
      >
        {history.length === 0 ? (
          <p style={{ color: '#999', textAlign: 'center', margin: '20px 0' }}>
            Try searching for: "modern sofa", "wooden chair", "office desk"
          </p>
        ) : (
          history.map((line, index) => (
            <div
              key={index}
              style={{
                marginBottom: '10px',
                lineHeight: '1.4',
                color: line.includes('Error') ? '#dc3545' : line.startsWith('AI>') ? '#2b7a78' : '#333',
                fontWeight: line.startsWith('AI>') ? '600' : '500'
              }}
            >
              {line}
            </div>
          ))
        )}
      </div>

      {/* Products Display */}
      {loading && (
        <div style={{ color: '#fff', fontSize: '18px', marginBottom: '20px' }}>
          <div style={{
            border: '4px solid rgba(255,255,255,0.3)',
            borderTop: '4px solid #fff',
            borderRadius: '50%',
            width: '40px',
            height: '40px',
            animation: 'spin 1s linear infinite',
            margin: '0 auto 10px'
          }} />
          Searching for products...
        </div>
      )}

      {!loading && products.length > 0 && (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
            gap: '20px',
            width: '100%',
            maxWidth: '1200px'
          }}
        >
          {products.map((product, idx) => (
            <div
              key={idx}
              style={{
                border: '1px solid #ddd',
                borderRadius: '12px',
                overflow: 'hidden',
                background: '#fff',
                boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
                textAlign: 'center',
                transition: 'transform 0.2s',
                cursor: 'pointer'
              }}
              onMouseEnter={(e) => e.currentTarget.style.transform = 'translateY(-5px)'}
              onMouseLeave={(e) => e.currentTarget.style.transform = 'translateY(0)'}
            >
              <img
                src={product.image || 'https://via.placeholder.com/250x200?text=No+Image'}
                alt={product.title}
                onError={(e) => e.target.src = 'https://via.placeholder.com/250x200?text=No+Image'}
                style={{ 
                  width: '100%', 
                  height: '200px', 
                  objectFit: 'cover',
                  background: '#f0f0f0'
                }}
              />
              <div style={{ padding: '15px' }}>
                <h3 style={{ 
                  margin: '0 0 10px', 
                  fontSize: '16px',
                  height: '40px',
                  overflow: 'hidden',
                  display: '-webkit-box',
                  WebkitLineClamp: 2,
                  WebkitBoxOrient: 'vertical'
                }}>
                  {product.title}
                </h3>
                <p style={{ 
                  margin: '5px 0', 
                  color: '#666',
                  fontSize: '14px'
                }}>
                  {product.brand}
                </p>
                <p style={{ 
                  margin: '10px 0', 
                  fontWeight: 'bold',
                  fontSize: '20px',
                  color: '#2b7a78'
                }}>
                  ${typeof product.price === 'number' ? product.price.toFixed(2) : product.price}
                </p>
                {product.similarity_score && (
                  <p style={{
                    margin: '10px 0 0',
                    fontSize: '12px',
                    color: '#28a745',
                    fontWeight: 'bold'
                  }}>
                    {(product.similarity_score * 100).toFixed(1)}% Match
                  </p>
                )}
                <p style={{ 
                  margin: '10px 0 0', 
                  color: '#555',
                  fontSize: '13px',
                  lineHeight: '1.4',
                  height: '60px',
                  overflow: 'hidden',
                  display: '-webkit-box',
                  WebkitLineClamp: 3,
                  WebkitBoxOrient: 'vertical'
                }}>
                  {product.description}
                </p>
              </div>
            </div>
          ))}
        </div>
      )}

      <style>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
};

export default Home;