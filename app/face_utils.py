"""
Face Recognition Utilities
Niger Delta University - Facial Recognition Attendance System

Uses DeepFace for face verification (CPU only)
"""

import json
import base64
import numpy as np
import cv2
import os

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'

from deepface import DeepFace


def decode_base64_image(base64_string):
    """Convert base64 string to OpenCV image."""
    try:
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        
        image_bytes = base64.b64decode(base64_string)
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        return image
    except Exception as e:
        print(f"Error decoding image: {e}")
        return None


def extract_face_embedding(image):
    """
    Extract face embedding from an image using DeepFace.
    
    Args:
        image: OpenCV image (numpy array) or base64 string
        
    Returns:
        dict: Contains 'success', 'embedding', and 'message'
    """
    try:
        if isinstance(image, str):
            image = decode_base64_image(image)
            
        if image is None:
            return {'success': False, 'embedding': None, 'message': 'Invalid image'}
        
        embeddings = DeepFace.represent(
            img_path=image,
            model_name='Facenet',
            enforce_detection=True,
            detector_backend='opencv'
        )
        
        if embeddings and len(embeddings) > 0:
            embedding = embeddings[0]['embedding']
            return {
                'success': True,
                'embedding': embedding,
                'message': 'Face embedding extracted successfully'
            }
        else:
            return {'success': False, 'embedding': None, 'message': 'No face detected in image'}
            
    except Exception as e:
        error_msg = str(e)
        if 'Face could not be detected' in error_msg:
            return {'success': False, 'embedding': None, 'message': 'No face detected. Please ensure your face is clearly visible.'}
        return {'success': False, 'embedding': None, 'message': f'Error processing image: {error_msg}'}


def embedding_to_json(embedding):
    """Convert embedding numpy array to JSON string for database storage."""
    if isinstance(embedding, np.ndarray):
        return json.dumps(embedding.tolist())
    return json.dumps(embedding)


def json_to_embedding(json_string):
    """Convert JSON string back to numpy array."""
    return np.array(json.loads(json_string))


def verify_face(image, stored_embedding_json, threshold=0.4):
    """
    Verify if the face in the image matches the stored embedding.
    
    Args:
        image: OpenCV image or base64 string
        stored_embedding_json: JSON string of stored embedding
        threshold: Distance threshold for matching (lower = stricter)
        
    Returns:
        dict: Contains 'verified', 'distance', and 'message'
    """
    try:
        result = extract_face_embedding(image)
        
        if not result['success']:
            return {'verified': False, 'distance': None, 'message': result['message']}
        
        new_embedding = np.array(result['embedding'])
        stored_embedding = json_to_embedding(stored_embedding_json)
        
        distance = np.linalg.norm(new_embedding - stored_embedding)
        
        verified = distance < threshold
        
        if verified:
            confidence = max(0, min(100, (1 - distance / threshold) * 100))
            return {
                'verified': True,
                'distance': float(distance),
                'confidence': confidence,
                'message': f'Face verified successfully! Confidence: {confidence:.1f}%'
            }
        else:
            return {
                'verified': False,
                'distance': float(distance),
                'message': 'Face does not match. Please try again.'
            }
            
    except Exception as e:
        return {'verified': False, 'distance': None, 'message': f'Verification error: {str(e)}'}
