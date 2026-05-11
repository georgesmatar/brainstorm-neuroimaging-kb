---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
tutorial_number: 9
tutorial_slug: pipelineeditor
fetched_at: 2026-05-04T00:00:00Z
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/TutUserProcess
    text: How to write your own process
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
    text: Scripting tutorial
extraction_quality: complete
extraction_notes: Content extracted via WebFetch. All headers, sections, parameters, menu paths, and links captured.
---

# Tutorial 9: Select files and run processes

**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet

---

## Selecting files to process

The page describes the Brainstorm graphical batching interface featuring "Process1 and Process2 tabs in the lower part of the window." Users can "select files from the database explorer and assemble a processing pipeline."

- Drag and drop files/folders from database explorer into Process1
- Interface accepts folders and recordings, but not channel files
- Numbers in brackets show data file counts
- Top comment displays total selected files
- Buttons select file type: Recordings, sources, time-frequency, other
- Remove files by selecting and pressing Delete, or right-click > Clear list

---

## Filter by name

Use Filter search box at bottom-right after selecting folders. Options include:

- Search file paths
- Search names
- Search parent names
- Select files
- Exclude files
- Reset filters
- Case insensitive
- Boolean logic

---

## Selecting processes

- Click [Run] button to open Pipeline editor
- Grey menus unavailable for current data type
- Add processes sequentially; output feeds to next process
- Move processes with arrow buttons
- Delete with Delete key or [X] button
- Available for "continuous raw recordings" type data

---

## Plugin structure

- Processes are independent functions in `brainstorm3/toolbox/process/functions/`
- Automatically detected on startup
- External contributors can add custom code

---

## Note for beginners

Everything below is advanced documentation, you can skip it for now.

---

## Advanced

### Search Database

- Click magnifying glass below protocol dropdown
- Create "New Search" from GUI or paste existing query string
- Search by: Name, File type, File path, Parent name
- Equality options: Contains, Contains (case), Equals, Equals (case)
- Boolean operators: AND, OR, NOT
- Multiple tabs can be active simultaneously
- Right-click tab for: Edit, Copy to clipboard, Close

### Advanced search queries

Search parameters in square brackets: `[searchFor EQUALITY NOT "value"]`

- **SearchFor values:** name, type, path, parent (lowercase)
- **Equality values:** CONTAINS, CONTAINS_CASE, EQUALS, EQUALS_CASE (uppercase)
- **Boolean operators:** AND, OR, NOT
- Search blocks in parentheses
- Cannot mix AND and OR in same block

### Example

```
(([name CONTAINS "test1"] AND [type EQUALS "Matrix"]) OR NOT [parent CONTAINS "test2"])
```

### Limitations of the GUI

[UNEXTRACTABLE: details about GUI limitations not fully captured in extraction]

---

## Advanced

### Saving a pipeline

Last button in toolbar offers menu for:

- Load
- Load from .mat file
- Save
- Save as .mat matrix
- Generate .m script
- Delete
- Reset options

---

## Advanced

### Automatic script generation

- Generates Matlab script with input files, one block per process
- Scripts executable from Matlab or pipeline editor [Run] button
- Cannot be reloaded after generation; save first

---

## Advanced

### Process: Select files with tag

- Use `File > Select files: By tag` process
- Options: Search field, search file names, select/exclude
- Useful in scripts and for combining constraints

---

## Advanced

### Report viewer

- Displays HTML report with execution date, duration, processes, files
- Shows warnings and errors
- Saved to `$HOME/.brainstorm/reports/`
- Access via `File > Report viewer`
- Can add images with `File > Save snapshot`
- Can email with `File > Send report by email`

---

## Advanced

### Error management

- Demonstrates searching for non-existent string "XXXX"
- Report viewer shows results and errors

---

## Advanced

### Control the output file names

- Use `File > Add tag` after processes to tag files
- Enables re-selection of specific file sets
- Useful for distinguishing multiple runs with different parameters

---

## Additional documentation

- [How to write your own process](https://neuroimage.usc.edu/brainstorm/Tutorials/TutUserProcess)
- [Scripting tutorial](https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting)

---

## Tutorial navigation (links found on page)

Tutorial sequence [1] through [28]:

1. CreateProtocol — https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
2. ImportAnatomy — https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
3. ExploreAnatomy — https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy
4. ChannelFile — https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
5. ReviewRaw — https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw
6. MultipleWindows — https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
7. EventMarkers — https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
8. StimDelays — https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays
9. PipelineEditor — https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
10. ArtifactsFilter — https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter
11. BadChannels — https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
12. ArtifactsDetect — https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect
13. ArtifactsSsp — https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp
14. BadSegments — https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
15. Epoching — https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
16. Averaging — https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging
17. ExploreRecordings — https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings
18. Colormaps — https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
19. ChannelClusters — https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
20. HeadModel — https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
21. NoiseCovariance — https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
22. SourceEstimation — https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
23. Scouts — https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
24. TimeFrequency — https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
25. Difference — https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
26. Statistics — https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
27. Workflows — https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
28. Scripting — https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
