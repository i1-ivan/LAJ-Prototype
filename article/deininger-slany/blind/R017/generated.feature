Feature: Member Profile Description
  As a site member
  I want to describe myself on my profile
  So others can learn about me

  Scenario: Add basic profile description
    Given I am a logged-in site member
    When I edit my profile description
    And I enter a biography about myself
    And I save my profile
    Then my biography should be visible on my public profile

Feature: Scrum Practitioner Application
  As a site member
  I want to apply to become a Certified Scrum Practitioner
  So I can earn that designation

  Scenario: Submit Practitioner application
    Given I am a logged-in site member
    When I navigate to the Practitioner application
    And I complete all required fields
    And I submit the application
    Then my application should be marked as pending review

  Scenario: Display practitioner details on profile
    Given I am a Certified Scrum Practitioner
    When I edit my profile
    And I add details about my Scrum experience
    And I save my profile
    Then my practitioner details should be visible on my public profile

Feature: Scrum Trainer Application
  As a site member
  I want to apply to become a Certified Scrum Trainer
  So I can teach and certify others

  Scenario: Submit Trainer application
    Given I am a logged-in site member
    When I navigate to the Trainer application
    And I complete all required fields
    And I submit the application
    Then my application should be marked as pending review

  Scenario: Display trainer details on profile
    Given I am a Certified Scrum Trainer
    When I edit my profile
    And I add details about my teaching experience
    And I save my profile
    Then my trainer details should be visible on my public profile
