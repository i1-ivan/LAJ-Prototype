Feature: Retrieve pet by ID

  Scenario: Retrieve an existing pet
    Given a pet with ID 123 exists
    And the request has valid authorization
    When I send a GET request to "/pet/123" with Accept "application/json"
    Then the response status is 200
