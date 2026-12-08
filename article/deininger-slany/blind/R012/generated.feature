Feature: Site member profile and certification applications

  Scenario: Site member describes themselves in a semi-structured way
    Given I am a site member
    When I complete the semi-structured description fields on my profile page
    Then my description is saved to my profile page
    And other members can view my description on my page

  Scenario: Site member applies to become a Certified Scrum Practitioner
    Given I am a site member
    When I fill out and submit the Certified Scrum Practitioner application
    Then my application to become a Certified Scrum Practitioner is recorded

  Scenario: Practitioner adds additional profile details
    Given I am a certified Practitioner
    When I add additional details about my experience to my profile page
    Then the additional details are saved to my profile page
    And other members can view my experience details on my page

  Scenario: Site member applies to become a Certified Scrum Trainer
    Given I am a site member
    When I fill out and submit the Certified Scrum Trainer application
    Then my application to become a Certified Scrum Trainer is recorded

  Scenario: Trainer adds additional profile details
    Given I am a certified Trainer
    When I add additional details about myself to my profile page
    Then the additional details are saved to my profile page
    And other members can view my trainer details on my page
