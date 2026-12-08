Feature: Member Profile Page
  As a site member
  I want to describe myself on my own page in a semi-structured way
  So that others can learn about me

  Scenario: Site member creates a profile description
    Given I am a registered site member
    When I fill out the semi-structured fields on my profile page
    And I save my profile
    Then my profile page displays the information I provided
    And other members can view my profile description

  Scenario: Site member updates an existing profile description
    Given I am a registered site member with an existing profile
    When I update the semi-structured fields on my profile page
    And I save my profile
    Then my profile page reflects the updated information

Feature: Certified Scrum Practitioner Application
  As a site member
  I want to fill out an application to become a Certified Scrum Practitioner
  So that I can earn that designation

  Scenario: Site member submits a complete Certified Scrum Practitioner application
    Given I am a registered site member
    When I complete all required fields of the Certified Scrum Practitioner application
    And I submit the application
    Then the application is recorded as submitted
    And I receive confirmation that my application was received

  Scenario: Site member attempts to submit an incomplete Certified Scrum Practitioner application
    Given I am a registered site member
    When I submit the Certified Scrum Practitioner application with required fields missing
    Then the application is not submitted
    And I am informed which required fields are missing

Feature: Practitioner Profile Details
  As a Practitioner
  I want to include additional details about me in my profile page
  So that I can showcase my experience

  Scenario: Practitioner adds additional experience details to their profile
    Given I am a certified Scrum Practitioner
    When I add additional experience details to my profile page
    And I save my profile
    Then my profile page displays the additional experience details

  Scenario: Practitioner updates their showcased experience details
    Given I am a certified Scrum Practitioner with existing additional details on my profile
    When I update my experience details on my profile page
    And I save my profile
    Then my profile page reflects the updated experience details

Feature: Certified Scrum Trainer Application
  As a site member
  I want to fill out an application to become a Certified Scrum Trainer
  So that I can teach CSM and CSPO courses and certify others

  Scenario: Site member submits a complete Certified Scrum Trainer application
    Given I am a registered site member
    When I complete all required fields of the Certified Scrum Trainer application
    And I submit the application
    Then the application is recorded as submitted
    And I receive confirmation that my application was received

  Scenario: Site member attempts to submit an incomplete Certified Scrum Trainer application
    Given I am a registered site member
    When I submit the Certified Scrum Trainer application with required fields missing
    Then the application is not submitted
    And I am informed which required fields are missing

Feature: Trainer Profile Details
  As a Trainer
  I want to include additional details in my profile page about me
  So that others can learn about me and decide if I am the right trainer for them

  Scenario: Trainer adds additional details to showcase their training background
    Given I am a certified Scrum Trainer
    When I add additional details to my profile page
    And I save my profile
    Then my profile page displays the additional details
    And other members can view these details when deciding on a trainer

  Scenario: Trainer updates their additional profile details
    Given I am a certified Scrum Trainer with existing additional details on my profile
    When I update my additional details on my profile page
    And I save my profile
    Then my profile page reflects the updated details
