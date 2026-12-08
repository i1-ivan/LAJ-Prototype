Feature: Member Profile and Certification
  As a site member, I want to describe myself on my own page in a semi-structured way, 
  so that others can learn about me.

  Background:
    Given I am a site member

  Scenario: Describe myself on my profile page
    When I fill out my profile information
    Then my profile page displays my semi-structured description

  Scenario: Apply to become a Certified Scrum Practitioner
    When I fill out the Certified Scrum Practitioner application
    Then my application is submitted for review

  Scenario: Display additional details as a Certified Scrum Practitioner
    Given I am a Certified Scrum Practitioner
    When I add additional details to my profile
    Then my profile page displays my additional details

  Scenario: Apply to become a Certified Scrum Trainer
    When I fill out the Certified Scrum Trainer application
    Then my application is submitted for review

  Scenario: Display additional details as a Certified Scrum Trainer
    Given I am a Certified Scrum Trainer
    When I add additional details to my profile
    Then my profile page displays my additional details for others to learn about me
