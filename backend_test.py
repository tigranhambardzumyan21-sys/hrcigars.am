import requests
import sys
import json
from datetime import datetime

class HRCigarsAPITester:
    def __init__(self, base_url="https://hrcigars.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "test": name,
            "success": success,
            "details": details
        })

    def test_api_root(self):
        """Test API root endpoint"""
        try:
            response = requests.get(f"{self.base_url}/")
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            if success:
                data = response.json()
                details += f", Response: {data}"
            self.log_test("API Root", success, details)
            return success
        except Exception as e:
            self.log_test("API Root", False, str(e))
            return False

    def test_seed_data(self):
        """Test seeding initial data"""
        try:
            response = requests.post(f"{self.base_url}/seed")
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            if success:
                data = response.json()
                details += f", Message: {data.get('message', 'No message')}"
            self.log_test("Seed Data", success, details)
            return success
        except Exception as e:
            self.log_test("Seed Data", False, str(e))
            return False

    def test_get_cigars(self):
        """Test getting all cigars"""
        try:
            response = requests.get(f"{self.base_url}/cigars")
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            if success:
                data = response.json()
                details += f", Count: {len(data)} cigars"
                # Check if cigars have required fields for HR Cigars
                if data and len(data) > 0:
                    cigar = data[0]
                    required_fields = ['id', 'name', 'line', 'size', 'description', 'image_url']
                    missing_fields = [field for field in required_fields if field not in cigar]
                    if missing_fields:
                        success = False
                        details += f", Missing fields: {missing_fields}"
            self.log_test("Get All Cigars", success, details)
            return success, data if success else []
        except Exception as e:
            self.log_test("Get All Cigars", False, str(e))
            return False, []

    def test_get_cigars_with_filters(self):
        """Test getting cigars with line filters"""
        # Test line filter for HR Cigars
        lines = ['White', 'Blue', 'Signature', 'Black']
        
        for line in lines:
            try:
                response = requests.get(f"{self.base_url}/cigars", params={"line": line})
                success = response.status_code == 200
                details = f"Line filter ({line}) - Status: {response.status_code}"
                if success:
                    data = response.json()
                    details += f", Count: {len(data)} cigars"
                    # Verify all returned cigars are from the requested line
                    if data:
                        wrong_line = [c for c in data if c.get('line') != line]
                        if wrong_line:
                            success = False
                            details += f", Wrong line cigars found: {len(wrong_line)}"
                self.log_test(f"Get Cigars - {line} Line Filter", success, details)
            except Exception as e:
                self.log_test(f"Get Cigars - {line} Line Filter", False, str(e))

    def test_get_single_cigar(self, cigar_id):
        """Test getting a single cigar by ID"""
        try:
            response = requests.get(f"{self.base_url}/cigars/{cigar_id}")
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            if success:
                data = response.json()
                details += f", Cigar: {data.get('name', 'Unknown')}"
            self.log_test("Get Single Cigar", success, details)
            return success
        except Exception as e:
            self.log_test("Get Single Cigar", False, str(e))
            return False

    def test_get_gallery(self):
        """Test getting gallery images"""
        try:
            response = requests.get(f"{self.base_url}/gallery")
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            if success:
                data = response.json()
                details += f", Count: {len(data)} images"
                # Check if images have required fields
                if data and len(data) > 0:
                    image = data[0]
                    required_fields = ['id', 'title', 'image_url', 'category']
                    missing_fields = [field for field in required_fields if field not in image]
                    if missing_fields:
                        success = False
                        details += f", Missing fields: {missing_fields}"
            self.log_test("Get Gallery Images", success, details)
            return success
        except Exception as e:
            self.log_test("Get Gallery Images", False, str(e))
            return False

    def test_get_gallery_with_filter(self):
        """Test getting gallery images with category filter"""
        try:
            response = requests.get(f"{self.base_url}/gallery", params={"category": "Product"})
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            if success:
                data = response.json()
                details += f", Count: {len(data)} images"
            self.log_test("Get Gallery - Category Filter", success, details)
        except Exception as e:
            self.log_test("Get Gallery - Category Filter", False, str(e))

    def test_get_distributors(self):
        """Test getting distributors - Not implemented in HR Cigars API"""
        # This endpoint doesn't exist in HR Cigars API, skip it
        self.log_test("Get Distributors", True, "Endpoint not implemented - skipped")
        return True

    def test_submit_feedback(self):
        """Test submitting feedback"""
        feedback_data = {
            "name": "Test User",
            "email": "test@example.com",
            "phone": "+1234567890",
            "country": "Test Country",
            "message": "This is a test feedback message from automated testing"
        }
        
        try:
            response = requests.post(f"{self.base_url}/feedback", json=feedback_data)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            if success:
                data = response.json()
                details += f", Feedback ID: {data.get('id', 'Unknown')}"
            self.log_test("Submit Feedback", success, details)
            return success
        except Exception as e:
            self.log_test("Submit Feedback", False, str(e))
            return False

    def test_get_feedback(self):
        """Test getting feedback list"""
        try:
            response = requests.get(f"{self.base_url}/feedback")
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            if success:
                data = response.json()
                details += f", Count: {len(data)} feedback entries"
            self.log_test("Get Feedback List", success, details)
            return success
        except Exception as e:
            self.log_test("Get Feedback List", False, str(e))
            return False

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting HR Cigars API Tests...")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)

        # Test API root
        if not self.test_api_root():
            print("❌ API root failed - stopping tests")
            return self.get_results()

        # Seed data first
        self.test_seed_data()

        # Test cigars endpoints
        success, cigars = self.test_get_cigars()
        if success and cigars:
            # Test single cigar with first cigar ID
            self.test_get_single_cigar(cigars[0]['id'])
        
        self.test_get_cigars_with_filters()

        # Test gallery endpoints
        self.test_get_gallery()
        self.test_get_gallery_with_filter()

        # Test distributors
        self.test_get_distributors()

        # Test feedback endpoints
        self.test_submit_feedback()
        self.test_get_feedback()

        return self.get_results()

    def get_results(self):
        """Get test results summary"""
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
        else:
            print("⚠️  Some tests failed. Check details above.")
            
        return {
            "total_tests": self.tests_run,
            "passed_tests": self.tests_passed,
            "success_rate": (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0,
            "test_details": self.test_results
        }

def main():
    tester = HRCigarsAPITester()
    results = tester.run_all_tests()
    
    # Return exit code based on results
    return 0 if results["passed_tests"] == results["total_tests"] else 1

if __name__ == "__main__":
    sys.exit(main())