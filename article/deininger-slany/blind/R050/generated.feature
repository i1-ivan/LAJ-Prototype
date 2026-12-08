Feature: Member Profiles and Certifications
  In order to represent myself and advance my professional standing
  As a user of the site
  I want to manage my profile and apply for certifications

  Background:
    Given the following users exist:
      | name      | role                          |
      | Sam       | Site Member                   |
      | Pat       | Certified Scrum Practitioner  |
      | Terry     | Certified Scrum Trainer       |

  Scenario: A site member can describe themselves on their profile page
    Given I am logged in as the "Site Member" Sam
    When I view my profile page
    Then I should see a section for my personal description

  Scenario: A site member can apply for Practitioner certification
    Given I am logged in as the "Site Member" Sam
    When I start an application for "Certified Scrum Practitioner"
    Then I should be presented with the practitioner application form

  Scenario: A Practitioner has an enhanced profile to showcase experience
    Given I am logged in as the "Certified Scrum Practitioner" Pat
    When I view my profile page
    Then I should see a section for my personal description
    And I should see a section to showcase my practitioner experience

  Scenario: A site member can apply for Trainer certification
    Given I am logged in as the "Site Member" Sam
    When I start an application for "Certified Scrum Trainer"
    Then I should be presented with the trainer application form

  Scenario: A Trainer has an enhanced profile for prospective students
    Given I am logged in as the "Certified Scrum Trainer" Terry
    When I view my profile page
    Then I should see a section for my personal description
    And I should see a section with my details for prospective students
