Feature: Dataset Deposit
  As a depositor, I want multiple ways to deposit and maintain my datasets easily, using familiar interfaces and without needing to convert my files.

  Background:
    Given I am a logged-in depositor

  Scenario: Successfully deposit a dataset via the web interface
    When I start a new dataset deposit
    And I provide the required metadata
    And I upload a data file
    And I submit the deposit
    Then the dataset is successfully deposited
    And I can view the new dataset record

  Scenario: Maintain an existing dataset via the web interface
    Given I have a previously deposited dataset
    When I choose to edit the dataset's metadata
    And I update the title of the dataset
    And I save the changes
    Then the dataset's record should show the updated title

  Scenario Outline: Initiate a deposit from an external research management system
    Given I am working within the "<System>"
    And I have a research output ready for deposit
    When I choose to deposit the output from the "<System>" interface
    Then I am taken to the repository deposit form
    And the form is pre-populated with metadata from "<System>"

    Examples:
      | System                      |
      | Pure                        |
      | a Virtual Research Environment |

  Scenario: Deposit a dataset with multiple file formats
    Given I am starting a new dataset deposit
    When I upload a dataset containing a text file, a spreadsheet, and an image file
    And I complete the deposit submission
    Then the dataset is successfully deposited
    And the record contains all three uploaded files in their original format
