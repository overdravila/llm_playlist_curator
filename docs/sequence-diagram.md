# Sequence diagram — current implementation

High-level runtime flow for `python -m deezer_playlist_generator` (entry via `create_playlist.main`).

Tracks come from the hardcoded `catalog.TRACKS` list. `ProgramIntake` collects preferences (keywords, track count, obscure preference, Deezer creation flag); today only `create_on_deezer` affects the run. `OllamaClient` exists but is not wired into this path.

```mermaid
sequenceDiagram
    actor User
    participant Main as create_playlist
    participant Intake as ProgramIntake
    participant Deezer as DeezerMcpClient
    participant MCP as "mcp-deezer stdio"
    participant Creator as PlaylistCreator
    participant Catalog as catalog
    participant Resolver as TrackResolver
    participant Matching as matching
    participant Norm as normalization

    User->>Main: run CLI
    Main->>Intake: collect()
    Intake->>User: welcome and prompts
    User-->>Intake: answers
    Intake-->>Main: PlaylistPreferences

    Main->>Deezer: connect()
    Deezer->>MCP: start mcp-deezer and initialize session
    MCP-->>Deezer: ready session
    Deezer-->>Main: DeezerMcpClient

    Main->>Creator: run()
    Creator->>Catalog: TRACKS TITLE DESCRIPTION
    Catalog-->>Creator: seed TrackRequest list and metadata

    loop for each TrackRequest
        Creator->>Resolver: resolve(request)
        Resolver->>Deezer: search_tracks artist title
        Deezer->>MCP: call_tool search
        MCP-->>Deezer: tracks.items
        Deezer-->>Resolver: candidates

        Resolver->>Matching: rank_candidates
        Matching->>Norm: similarity per alias
        Norm-->>Matching: scores
        Matching-->>Resolver: ranked matches or empty

        alt confident primary match
            Resolver-->>Creator: best track dict
        else no confident match
            loop for each fallback query
                Resolver->>Deezer: search_tracks fallback query
                Deezer->>MCP: call_tool search
                MCP-->>Deezer: tracks.items
                Deezer-->>Resolver: fallback candidates
            end
            Resolver->>Matching: rank_candidates combined
            Matching->>Norm: similarity
            Norm-->>Matching: scores
            Matching-->>Resolver: ranked matches or empty
            Resolver-->>Creator: track dict or None
        end

        alt not found or error or duplicate ID
            Creator->>Creator: mark unresolved
        else matched
            Creator->>Creator: append to matches
        end
    end

    alt any unresolved
        Creator->>User: print unresolved and abort
    else all resolved
        Creator->>User: print playlist preview

        alt create_on_deezer is false
            Creator->>User: dump playlist JSON
        else create_on_deezer is true
            Creator->>User: confirm create y or N
            alt user declines
                Creator->>User: cancelled
            else user confirms
                Creator->>Deezer: create_playlist
                Deezer->>MCP: call_tool create_playlist
                MCP-->>Deezer: created payload
                Deezer-->>Creator: response
                Creator->>User: print creation response
            end
        end
    end

    Main->>Deezer: close context
```
