# ARC-Recovery-20261105

Saved ARC failure-control repair and bounded archive-recovery acceptance; no fresh provider acquisition.

Documentary control-dependency abstraction. Not executable: conditions, retries, timeouts, token scheduling and connector effects remain authoritative in the Power Automate definition.

```mermaid
flowchart TB
  subgraph s0["root"]
    s0t0(["Recurrence / Recurrence"])
    s0n0["Commit_manifest / OpenApiConnection"]
    s0n1["Create_exclusive_folder / OpenApiConnection"]
    s0n2["Guard_exclusive_folder / Compose"]
    s0n3["Guard_manifest_coverage / Compose"]
    s0n4["Guard_source_policy / Compose"]
    s0n5["Initialize_Files / InitializeVariable"]
    s0n6["Initialize_FirstKeys / InitializeVariable"]
    s0n7["Initialize_Keys / InitializeVariable"]
    s0n8["Initialize_Page / InitializeVariable"]
    s0n9["Initialize_PageFailed / InitializeVariable"]
    s0n10["Initialize_Pages / InitializeVariable"]
    s0n11["Initialize_Rows / InitializeVariable"]
    s0n12["Initialize_Total / InitializeVariable"]
    s0n13["Manifest / Compose"]
    s0n14["Parse_source_catalogue / ParseJson"]
    s0t0 --> s0n14
    s0n15["Read_manifest / OpenApiConnection"]
    s0n16["Run_folder / Compose"]
    s0n17["Selected_source_policy / Query"]
    s0n18["Two_complete_reads / Foreach"]
    s0n19["Verify_manifest / Compose"]
    s0n13 -->|"Succeeded"| s0n0
    s0n16 -->|"Succeeded"| s0n1
    s0n1 -->|"Succeeded"| s0n2
    s0n18 -->|"Succeeded"| s0n3
    s0n17 -->|"Succeeded"| s0n4
    s0n4 -->|"Succeeded"| s0n5
    s0n7 -->|"Succeeded"| s0n6
    s0n11 -->|"Succeeded"| s0n7
    s0n5 -->|"Succeeded"| s0n8
    s0n6 -->|"Succeeded"| s0n9
    s0n12 -->|"Succeeded"| s0n10
    s0n10 -->|"Succeeded"| s0n11
    s0n8 -->|"Succeeded"| s0n12
    s0n3 -->|"Succeeded"| s0n13
    s0n0 -->|"Succeeded"| s0n15
    s0n9 -->|"Succeeded"| s0n16
    s0n14 -->|"Succeeded"| s0n17
    s0n2 -->|"Succeeded"| s0n18
    s0n15 -->|"Succeeded"| s0n19
  end
  subgraph s1["root/Two_complete_reads/body"]
    s1n0["Compare_key_sets / If"]
    s1n1["Guard_complete_set / Compose"]
    s1n2["Guard_page_entry / Compose"]
    s1n3["Latch_set_failure / SetVariable"]
    s1n4["Read_pages / Until"]
    s1n5["Reset_Keys / SetVariable"]
    s1n6["Reset_Page / SetVariable"]
    s1n7["Reset_Rows / SetVariable"]
    s1n1 -->|"Succeeded"| s1n0
    s1n4 -->|"Succeeded"| s1n1
    s1n5 -->|"Succeeded"| s1n2
    s1n0 -->|"Failed / TimedOut / Skipped"| s1n3
    s1n2 -->|"Succeeded"| s1n4
    s1n7 -->|"Succeeded"| s1n5
    s1n6 -->|"Succeeded"| s1n7
  end
  subgraph s2["root/Two_complete_reads/body/Compare_key_sets/body"]
    s2n0["Keep_first_keys / SetVariable"]
  end
  subgraph s3["root/Two_complete_reads/body/Compare_key_sets/else"]
    s3n0["Guard_equal_keys / Compose"]
  end
  subgraph s4["root/Two_complete_reads/body/Read_pages/body"]
    s4n0["Compare_passes / If"]
    s4n1["Guard_HTTP / Compose"]
    s4n2["Guard_exact_page / Compose"]
    s4n3["Guard_keys / Compose"]
    s4n4["Guard_no_duplicate_keys / Compose"]
    s4n5["HTTP_Page / Http"]
    s4n6["Increment_page / IncrementVariable"]
    s4n7["Increment_rows / IncrementVariable"]
    s4n8["Invalid_keys / Query"]
    s4n9["Latch_http_failure / SetVariable"]
    s4n10["Latch_page_failure / SetVariable"]
    s4n11["Merged_keys / Compose"]
    s4n12["Page_keys / Select"]
    s4n13["Parse_Page / ParseJson"]
    s4n14["Raw_Page / Compose"]
    s4n15["Read_Page / OpenApiConnection"]
    s4n16["Record_Page / AppendToArrayVariable"]
    s4n17["Save_Page / OpenApiConnection"]
    s4n18["Set_keys / SetVariable"]
    s4n19["Set_pages / SetVariable"]
    s4n20["Set_total / SetVariable"]
    s4n21["Verify_Page / Compose"]
    s4n7 -->|"Succeeded"| s4n0
    s4n16 -->|"Succeeded"| s4n1
    s4n13 -->|"Succeeded"| s4n2
    s4n8 -->|"Succeeded"| s4n3
    s4n11 -->|"Succeeded"| s4n4
    s4n0 -->|"Succeeded"| s4n6
    s4n18 -->|"Succeeded"| s4n7
    s4n19 -->|"Succeeded"| s4n8
    s4n5 -->|"Failed / TimedOut / Skipped"| s4n9
    s4n6 -->|"Failed / TimedOut / Skipped"| s4n10
    s4n12 -->|"Succeeded"| s4n11
    s4n3 -->|"Succeeded"| s4n12
    s4n1 -->|"Succeeded"| s4n13
    s4n5 -->|"Succeeded / Failed / TimedOut"| s4n14
    s4n17 -->|"Succeeded"| s4n15
    s4n21 -->|"Succeeded"| s4n16
    s4n14 -->|"Succeeded"| s4n17
    s4n4 -->|"Succeeded"| s4n18
    s4n20 -->|"Succeeded"| s4n19
    s4n2 -->|"Succeeded"| s4n20
    s4n15 -->|"Succeeded"| s4n21
  end
  subgraph s5["root/Two_complete_reads/body/Read_pages/body/Compare_passes/body"]
    s5n0["First_page / Compose"]
    s5n1["Guard_full_page_replay / Compose"]
    s5n2["Read_first_pass_page / OpenApiConnection"]
    s5n2 -->|"Succeeded"| s5n0
    s5n0 -->|"Succeeded"| s5n1
  end
  subgraph s6["root/Two_complete_reads/body/Read_pages/body/Compare_passes/else"]
  end
  s0n18 -. "nested scope" .-> s1
  s1n0 -. "nested scope" .-> s2
  s1n0 -. "nested scope" .-> s3
  s1n4 -. "nested scope" .-> s4
  s4n0 -. "nested scope" .-> s5
  s4n0 -. "nested scope" .-> s6
```

## Visio page / nested scope mapping

1. `root`
2. `root/Two_complete_reads/body`
3. `root/Two_complete_reads/body/Compare_key_sets/body`
4. `root/Two_complete_reads/body/Compare_key_sets/else`
5. `root/Two_complete_reads/body/Read_pages/body`
6. `root/Two_complete_reads/body/Read_pages/body/Compare_passes/body`
7. `root/Two_complete_reads/body/Read_pages/body/Compare_passes/else`
