Feature: User Profile and Certification Application

  Scenario: Site member describes themselves on their own page
    Given I am a site member
    When I describe myself on my own page in a semi-structured way
    Then others should be able to learn about me from my page

  Scenario: Site member applies to become a Certified Scrum Practitioner
    Given I am a site member
    When I fill out an application to become a Certified Scrum Practitioner
    Then I should be able to submit the application for review

  Scenario: Practitioner includes additional details in their profile
    Given I am a Practitioner
    When I include additional details about myself in my profile page
    Then my experience should be showcased on my profile page

  Scenario: Site member applies to become a Certified Scrum Trainer
    Given I am a site member
    When I fill out an application to become a Certified Scrum Trainer
    Then I should be able to submit the application to teach CSM and CSPO courses

  Scenario: Trainer includes additional details in their profile
    Given I am a Trainer
    When I include additional details about myself in my profile page
    Then others should be able to learn about me and decide if I am the right trainer for them
