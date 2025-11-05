# ml/phishing_detector.py
import joblib
import re
from typing import Dict, Union

# Constants for model paths
MODEL_PATH = 'models/phishing_model.pkl'
VECTORIZER_PATH = 'models/phishing_vectorizer.pkl'

class PhishingDetector:
    """
    A class for detecting phishing URLs using a pre-trained machine learning model.
    
    Attributes:
        model: The loaded machine learning model.
        vectorizer: The loaded text vectorizer (e.g., TF-IDF).
    """
    
    def __init__(self, model_path: str = MODEL_PATH, vectorizer_path: str = VECTORIZER_PATH):
        """
        Initializes the PhishingDetector by loading the model and vectorizer.
        
        Args:
            model_path (str): Path to the pickled model file.
            vectorizer_path (str): Path to the pickled vectorizer file.
        
        Raises:
            FileNotFoundError: If the model or vectorizer file is not found.
            Exception: For other loading errors.
        """
        try:
            self.model = joblib.load(model_path)
            self.vectorizer = joblib.load(vectorizer_path)
        except FileNotFoundError as e:
            raise FileNotFoundError(f"Model or vectorizer file not found: {e}")
        except Exception as e:
            raise Exception(f"Error loading model or vectorizer: {e}")
    
    def _clean_url(self, url: str) -> str:
        """
        Cleans and normalizes the input URL by stripping whitespace and ensuring it starts with 'http://' if no protocol is present.
        
        Args:
            url (str): The input URL string.
        
        Returns:
            str: The cleaned URL.
        """
        url = str(url).strip()
        if not re.match(r'https?://', url):
            url = 'http://' + url
        return url
    
    def _get_phishing_probability(self, X) -> float:
        """
        Computes the probability of the URL being phishing based on the model's predict_proba output.
        
        Args:
            X: The transformed input features.
        
        Returns:
            float: Probability of phishing (between 0 and 1).
        
        Raises:
            AttributeError: If the model does not support predict_proba.
        """
        if not hasattr(self.model, 'predict_proba'):
            raise AttributeError("Model does not support probability prediction.")
        
        proba = self.model.predict_proba(X)[0]
        classes = getattr(self.model, 'classes_', None)
        
        # If classes are present and align with proba shape
        if classes is not None and len(classes) == len(proba):
            lower_classes = [str(c).lower() for c in classes]
            
            # Direct string label mapping
            if 'phishing' in lower_classes:
                return float(proba[lower_classes.index('phishing')])
            
            # If we can find a "legit"-like class, use its complement
            for legit_name in ('legit', 'legitimate', 'benign', 'good'):
                if legit_name in lower_classes:
                    return float(1.0 - proba[lower_classes.index(legit_name)])
            
            # Numeric labels case: assume 0 => phishing, 1 => legit
            try:
                cls_list = list(classes)
                if 0 in cls_list and 1 in cls_list:
                    return float(proba[cls_list.index(0)])  # P(phishing) = column for class 0
            except Exception:
                pass
        
        # Fallbacks:
        # If binary and mapping unknown, default to first column as phishing
        if len(proba) == 2:
            return float(proba[0])
        # Else last column
        return float(proba[-1])
    
    def predict(self, url: str) -> Dict[str, Union[str, float]]:
        """
        Predicts whether the given URL is phishing or legitimate.
        
        Args:
            url (str): The URL to analyze.
        
        Returns:
            Dict[str, Union[str, float]]: A dictionary containing:
                - 'label': 'phishing' or 'legit'
                - 'probability': Probability of being phishing (0.0 to 1.0)
                - 'url': The cleaned URL
        
        Raises:
            Exception: For prediction errors.
        """
        cleaned_url = self._clean_url(url)
        X = self.vectorizer.transform([cleaned_url])
        
        try:
            prob_phish = self._get_phishing_probability(X)
            label = 'phishing' if prob_phish >= 0.5 else 'legit'
        except AttributeError:
            # Fallback if model doesn't have predict_proba
            pred = self.model.predict(X)[0]
            try:
                pred_int = int(pred)
                # Assume 1 => phishing in pure-predict fallback
                prob_phish = 0.99 if pred_int == 1 else 0.01
            except (ValueError, TypeError):
                # String labels fallback
                pred_str = str(pred).lower()
                is_phish = 'phish' in pred_str
                prob_phish = 0.99 if is_phish else 0.01
            
            label = 'phishing' if prob_phish >= 0.5 else 'legit'
        
        return {
            'label': label,
            'probability': prob_phish,
            'url': cleaned_url
        }

# Backward compatibility: Add the old function name as a wrapper
def predict_phishing(url: str) -> Dict[str, Union[str, float]]:
    """
    Backward-compatible wrapper for the old predict_phishing function.
    Uses the PhishingDetector class internally.
    
    Args:
        url (str): The URL to analyze.
    
    Returns:
        Dict[str, Union[str, float]]: Same as PhishingDetector.predict().
    """
    detector = PhishingDetector()
    return detector.predict(url)

# Example usage (can be removed in production)
if __name__ == "__main__":
    result = predict_phishing("example.com")  # Now works like old code!
    print(result)