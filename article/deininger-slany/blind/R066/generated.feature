Feature: Member profiles and certification applications

  Background:
    Given a site member is signed in

  Scenario: Site member describes themself on their own page
    When the site member saves a semi-structured self-description for their own page
    Then the member's page includes the saved semi-structured self-description
    And other site visitors can learn about the member from that self-description

  Scenario: Site member applies to become a Certified Scrum Practitioner
    When the site member submits a Certified Scrum Practitioner application
    Then a Certified Scrum Practitioner application is recorded for the site member
    And the application identifies the site member as applying for the Certified Scrum Practitioner designation

  Scenario: Certified Scrum Practitioner adds practitioner details to their profile
    Given the site member is a Certified Scrum Practitioner
    When the site member saves additional practitioner details for their profile
    Then the member's profile includes the saved practitioner details
    And other site visitors can learn about the member's experience from those practitioner details

  Scenario: Site member applies to become a Certified Scrum Trainer
    When the site member submits a Certified Scrum Trainer application
    Then a Certified Scrum Trainer application is recorded for the site member
    And the application identifies the site member as applying for the Certified Scrum Trainer designation

  Scenario: Certified Scrum Trainer adds trainer details to their profile
    Given the site member is a Certified Scrum Trainer
    When the site member saves additional trainer details for their profile
    Then the member's profile includes the saved trainer details
    And other site visitors can learn about the trainer from those trainer details
