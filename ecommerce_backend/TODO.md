# Elasticsearch Implementation TODO with just the tool call and nothing else: List

## Phase 1: Fix Errors in Existing Full-Text Search - DONE

### 1. Add Input Validation & Error Handling to FullTextSearchView - DONE
- [x] Add max length validation for search query (max 200 chars)
- [x] Add try-catch block for database errors
- [x] Sanitize special characters that could break SQL
- [x] Return consistent response format with error details

### 2. Fix BooleanSearchView SQL Injection Vulnerability - DONE
- [x] Escape/validate boolean operators (+, -, ", *)
- [x] Add input sanitization before passing to SQL only allow safe patterns

### 3. Add Proper Error Responses - DONE
- [x] Create standardized error response format across all endpoints
- [x] Handle connection.errors differently from other exceptions

### 4. Update ProductSerializer - OPTIONAL
- [ ] Add category field to serializer output (if needed)

## Phase 2: Implement Elasticsearch

### 5. Install Dependencies
- [ ] Ensure elasticsearch is in requirements.txt

### 6. Create Elasticsearch Configuration
- [ ] Add ELASTICSEARCH settings to settings.py

### 7. Create Documents Index
- [ ] Create products/documents.py defining ProductDocument

### 8. Create New ElasticSearch View
- [ ] Implement ElasticProductSearchView using elasticsearch-dsl

### 9. Add Management Commands
- [ ] Create sync_products_to_elasticsearch command
- [ ] Create rebuild_elasticsearch_index command

### 10. Update URLs
- [ ] Add new /search/elastic/ endpoint
