Feature: User Profile and Certification Applications

  Background:
    Given I am a registered site member

  Scenario: Describe myself on my profile page
    When I navigate to my profile page
    And I enter my personal description in the provided fields
    Then my description should be saved successfully
    And it should be visible to other site members

  Scenario: Apply to become a Certified Scrum Practitioner
    When I navigate to the application page for Certified Scrum Practitioner
    And I fill out the application form with my details
    And I submit the application
    Then I should receive a confirmation of my application submission

  Scenario: Include additional details as a Practitioner
    When I navigate to my profile page as a Practitioner
    And I enter additional details about my experience
    Then my additional details should be saved successfully
    And they should be visible to other site members

  Scenario: Apply to become a Certified Scrum Trainer
    When I navigate to the application page for Certified Scrum Trainer
    And I fill out the application form with my details
    And I submit the application
    Then I should receive a confirmation of my application submission

  Scenario: Include additional details as a Trainer
    When I navigate to my profile page as a Trainer
    And I enter additional details about my training experience
    Then my additional details should be saved successfully
    And they should be visible to other site members
