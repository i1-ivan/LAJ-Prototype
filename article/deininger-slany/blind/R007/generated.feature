Feature: Deposit and maintain datasets through familiar interfaces

  Scenario: Deposit a dataset via the web interface without installing software
    Given a depositor has access to the web interface
    When the depositor deposits a dataset through the web interface
    Then the dataset is successfully deposited
    And the depositor is not required to install any additional software

  Scenario: Maintain an existing dataset via the web interface
    Given a depositor has previously deposited a dataset
    When the depositor updates the dataset through the web interface
    Then the changes to the dataset are saved

  Scenario: The web interface is consistent with other University systems
    Given a depositor uses other University systems
    When the depositor accesses the deposit web interface
    Then the interface presents a look and feel familiar from other University systems

  Scenario: Deposit a dataset through Pure
    Given a depositor manages research outputs in Pure
    When the depositor deposits a dataset through Pure
    Then the dataset is successfully deposited
    And the dataset is available alongside the depositor's other research outputs in Pure

  Scenario: Maintain a dataset through Pure
    Given a depositor has previously deposited a dataset through Pure
    When the depositor updates the dataset through Pure
    Then the changes to the dataset are saved

  Scenario: Deposit a dataset through a Virtual Research Environment
    Given a depositor works within a Virtual Research Environment
    When the depositor deposits a dataset through the Virtual Research Environment
    Then the dataset is successfully deposited

  Scenario: Maintain a dataset through a workflow tool
    Given a depositor works within a familiar workflow tool
    When the depositor updates a dataset through the workflow tool
    Then the changes to the dataset are saved

  Scenario: Deposit files in their existing version and format
    Given a depositor has files in their current version and format
    When the depositor deposits those files
    Then the files are accepted as provided
    And the depositor is not required to convert the files to another format
    And the depositor is not required to locate a different version of the files
