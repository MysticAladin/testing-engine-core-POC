import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { eventsAPI, enrollmentsAPI } from '../services/api';

const EventDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [event, setEvent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [enrolling, setEnrolling] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });

  useEffect(() => {
    loadEvent();
  }, [id]);

  const loadEvent = async () => {
    try {
      const response = await eventsAPI.get(id);
      setEvent(response.data);
    } catch (err) {
      setMessage({ type: 'error', text: 'Failed to load event' });
    } finally {
      setLoading(false);
    }
  };

  const handleEnroll = async () => {
    setEnrolling(true);
    setMessage({ type: '', text: '' });

    try {
      await enrollmentsAPI.create(parseInt(id));
      setMessage({ 
        type: 'success', 
        text: 'Successfully enrolled! Your enrollment is pending approval.' 
      });
      setTimeout(() => navigate('/my-enrollments'), 2000);
    } catch (err) {
      setMessage({ 
        type: 'error', 
        text: err.response?.data?.detail || 'Failed to enroll' 
      });
    } finally {
      setEnrolling(false);
    }
  };

  if (loading) {
    return <div className="container mx-auto px-4 py-8">Loading event...</div>;
  }

  if (!event) {
    return <div className="container mx-auto px-4 py-8 text-red-600">Event not found</div>;
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-2xl mx-auto bg-white rounded-lg shadow-md p-8">
        <h1 className="text-3xl font-bold mb-4">{event.name}</h1>
        
        <div className="mb-6">
          <p className="text-gray-700 mb-4">{event.description}</p>
          <div className="flex items-center text-gray-600">
            <span className="mr-4">
              📅 {new Date(event.event_date).toLocaleDateString()}
            </span>
            <span>
              🕒 {new Date(event.event_date).toLocaleTimeString()}
            </span>
          </div>
        </div>

        {message.text && (
          <div className={`mb-4 px-4 py-3 rounded ${
            message.type === 'success' 
              ? 'bg-green-100 border border-green-400 text-green-700'
              : 'bg-red-100 border border-red-400 text-red-700'
          }`}>
            {message.text}
          </div>
        )}

        <div className="flex space-x-4">
          <button
            onClick={handleEnroll}
            disabled={enrolling}
            className="flex-1 bg-blue-600 text-white px-6 py-3 rounded hover:bg-blue-700 disabled:bg-gray-400"
          >
            {enrolling ? 'Enrolling...' : 'Enroll in Event'}
          </button>
          <button
            onClick={() => navigate('/')}
            className="flex-1 bg-gray-300 text-gray-700 px-6 py-3 rounded hover:bg-gray-400"
          >
            Back to Events
          </button>
        </div>
      </div>
    </div>
  );
};

export default EventDetail;
